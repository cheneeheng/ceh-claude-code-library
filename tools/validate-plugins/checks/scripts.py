"""scripts: *.sh pass `bash -n` (+ shellcheck if available); *.py compile, in a plugin's
`scripts/` and in each plugin or repo-local skill's `scripts/`.

`bash` and `shellcheck` are used when present and skipped otherwise, so a missing tool never causes
a false failure. CI runs both: GitHub-hosted Ubuntu runners ship them.
"""

from __future__ import annotations

import shutil
import subprocess
import sys

from common import REPO, check_bash, fail, main, plugin_dirs, rel, repo_skill_dirs


def check() -> None:
    have_shellcheck = shutil.which("shellcheck") is not None
    bash = check_bash()

    def run(cmd: list[str]) -> subprocess.CompletedProcess:
        # cwd=REPO + POSIX-relative paths so Git Bash on Windows resolves them.
        return subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)

    for d in plugin_dirs() + repo_skill_dirs():
        # A skill's own scripts/ too, since bundled scripts live in the skill that runs them.
        for script in sorted(
            [*(d / "scripts").glob("*"), *d.glob("skills/*/scripts/*")]
        ):
            where = rel(script)
            if script.suffix == ".sh":
                if bash:
                    r = run([bash, "-n", where])
                    if r.returncode != 0:
                        fail(where, f"bash syntax error: {r.stderr.strip()}")
                if have_shellcheck:
                    r = run(["shellcheck", "-S", "error", where])
                    if r.returncode != 0:
                        fail(where, f"shellcheck error:\n{r.stdout.strip()}")
            elif script.suffix == ".py":
                # In this process: a Python start per script took minutes on a busy machine.
                try:
                    compile(script.read_bytes(), where, "exec")
                except (SyntaxError, ValueError) as e:
                    fail(where, f"does not compile: {e}")


if __name__ == "__main__":
    sys.exit(main(check))
