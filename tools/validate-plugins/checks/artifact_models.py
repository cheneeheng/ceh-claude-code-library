"""artifact-models: each YAML format's `<name>-model.py` sits beside its `<name>-schema.md`, some skill
holds its `assets/<name>.template.yaml` (a skill that only reads the format carries none), and a
plugin carrying a model ships `artifact.py` and the two
artifact hooks (the `copies` check keeps their copies identical), unless it is one of `READERS`. A repo-local
skill's model needs the same two files and no plugin scripts. With uv, each template's keys
must also be exactly its model's, through `model_vs_template.py`, and each `.agents_workspace/product/plan/*.yaml`
must pass `artifact.py check`, so its generated Markdown is not stale."""

from __future__ import annotations

import importlib.util
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

from common import REPO, fail, main, plugin_dirs, rel, repo_skill_dirs

MODEL_SUFFIX = "-model.py"
# The scripts every plugin carrying a model ships, which must not drift between plugins.
SHARED_SCRIPTS = ("artifact.py", "artifact-render-hook.py", "generated-md-guard.py")
# Plugins whose skills only read a format (or, as write-fastapi-endpoints, render it themselves)
# carry the models in their skills and no hooks, per Phase 6 of
# .agents_workspace/product/plan/artifact-validation-formats.yaml. ceh-every-session left it when hand-off-session
# began writing handoff/v2 (.agents_workspace/product/plan/handoff-yaml.yaml), so it now ships the hooks, and
# the blog plugin when draft-post began writing blog-voice/v2 (.agents_workspace/product/plan/blog-voice-yaml.yaml).
# The three SEO skills left it when they joined that plugin as ceh-blog-and-seo, which carries the
# hooks (.agents_workspace/product/plan/merge-blog-and-seo.yaml).
READERS = {
    "ceh-documentation",
    "ceh-python-service",
}
CLI = REPO / "plugins" / "standalone" / "ceh-build-plan" / "scripts" / "artifact.py"


def _survives_refused_read() -> None:
    """On Windows, reading the Markdown while another render renames over it is refused
    (.agents_workspace/product/fix/render-reads-markdown-while-another-render-replaces-it.md): write_atomic
    must still write. artifact.py imports only the stdlib at the top, so this needs no uv."""
    spec = importlib.util.spec_from_file_location("artifact_cli", CLI)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory() as tmp:
        target = pathlib.Path(tmp) / "plan.md"
        target.write_text("old\n", encoding="utf-8")
        real = pathlib.Path.read_text

        def refused(self, *args, **kwargs):
            if self == target:
                raise PermissionError(13, "Permission denied", str(self))
            return real(self, *args, **kwargs)

        pathlib.Path.read_text = refused
        try:
            mod.write_atomic(target, "new\n")
            ok = real(target, encoding="utf-8") == "new\n"
        except Exception:
            ok = False
        finally:
            pathlib.Path.read_text = real
    if not ok:
        fail(rel(CLI), "write_atomic does not survive a refused read")


UNION_MODEL = """
from typing import Annotated, Literal, Union
from pydantic import BaseModel, Field
class Answered(BaseModel):
    state: Literal["answered"]
    answer: str
class Unanswered(BaseModel):
    state: Literal["unanswered"]
    question: str
class Demo(BaseModel):
    row: Annotated[Union[Answered, Unanswered], Field(discriminator="state")]
MODEL = Demo
"""


def _compares_union_rows(uv: str, script: pathlib.Path) -> None:
    """A row that is a union on `state` (workflow-spec/v2) is compared with the branch its
    template names: its own keys pass, another state's key fails."""
    for tmpl, want in (
        ("row:\n  state: answered\n  answer: <a>\n", 0),
        ("row:\n  state: answered\n  question: <q>\n", 1),
    ):
        with tempfile.TemporaryDirectory() as tmp:
            ref = pathlib.Path(tmp) / "plugins" / "p" / "skills" / "s" / "references"
            ref.mkdir(parents=True)
            (ref / "demo-model.py").write_text(UNION_MODEL, encoding="utf-8")
            (ref.parent / "assets").mkdir()
            (ref.parent / "assets" / "demo.template.yaml").write_text(
                tmpl, encoding="utf-8"
            )
            r = subprocess.run(
                [uv, "run", "--quiet", "--script", str(script), tmp],
                capture_output=True, text=True, encoding="utf-8", timeout=120,
            )  # fmt: skip
        if r.returncode != want:
            fail(
                rel(script),
                f"union row fixture exited {r.returncode}, want {want}: {r.stdout.strip()}",
            )


def check() -> None:
    _survives_refused_read()
    repo_dirs = repo_skill_dirs()
    dirs = plugin_dirs() + repo_dirs
    templates = {t.name for d in dirs for t in d.glob("**/assets/*.template.yaml")}
    for d in dirs:
        models = sorted(d.glob("**/references/*" + MODEL_SUFFIX))
        for model in models:
            name = model.name[: -len(MODEL_SUFFIX)]
            if not (model.parent / f"{name}-schema.md").is_file():
                fail(rel(model), f"no {name}-schema.md beside it")
            if f"{name}.template.yaml" not in templates:
                fail(rel(model), f"no skill holds {name}.template.yaml")
        if d in repo_dirs:
            continue
        for script in SHARED_SCRIPTS:
            path = d / "scripts" / script
            if models and d.name not in READERS and not path.is_file():
                fail(rel(d), f"carries a model but no scripts/{script}")

    # Comparing a template with its model needs pydantic, so it runs through uv: skipped without
    # uv, as shellcheck is in checks/scripts.py, but required in CI, which installs it.
    uv = shutil.which("uv")
    if not uv:
        if os.environ.get("CI"):
            fail(
                ".github/workflows/validate.yml",
                "uv is not installed, templates were not compared with their models",
            )
        else:
            print(
                "artifact-models: uv not installed, templates not compared with their models",
                file=sys.stderr,
            )
        return
    script = REPO / "tools" / "validate-plugins" / "model_vs_template.py"
    r = subprocess.run(
        [uv, "run", "--quiet", "--script", str(script), str(REPO)],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip
    for line in r.stdout.splitlines():
        where, _, problem = line.partition(": ")
        fail(where, f"does not match its model: {problem}")
    if r.returncode not in (0, 1) or (r.returncode == 1 and not r.stdout.strip()):
        fail(rel(script), f"exited {r.returncode}: {r.stderr.strip()[-300:]}")
    _compares_union_rows(uv, script)

    # This repo's own plan/v2 plans: a hand edit to the YAML outside Claude Code leaves its
    # generated Markdown stale, which no hook sees.
    # The plans live in the git-ignored workspace, so CI finds none and skips this step. A
    # workspace not yet migrated keeps them in the older plans/.
    for plan in sorted((REPO / ".agents_workspace" / "product").glob("plan*/*.yaml")):
        r = subprocess.run(
            [uv, "run", "--quiet", "--script", str(CLI), "check", str(plan)],
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )  # fmt: skip
        if r.returncode:
            fail(rel(plan), (r.stdout or r.stderr).strip()[-300:])


if __name__ == "__main__":
    sys.exit(main(check))
