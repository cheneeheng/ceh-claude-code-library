"""run-e2e.sh and run-system-tests.sh against a fake docker, bun, bunx and uv: no real stack."""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "checks"))

import common

PLUGINS = ROOT.parents[1] / "plugins" / "standalone"
E2E = PLUGINS / "ceh-web-frontend/scripts/run-e2e.sh"
SYSTEM = PLUGINS / "ceh-python-service/scripts/run-system-tests.sh"
STACK = {"docker-compose.test.yml": ""}
REMOTE = "https://staging.example.com"

# The file `stack` stands for the project's containers. `down -v` deletes it with its volumes.
DOCKER = """#!/usr/bin/env bash
echo "docker $*" >>calls
case "$*" in
*" ps "*) [[ -z "${FAKE_PS_FAILS:-}" ]] || exit 1; [[ ! -f stack ]] || echo 0123abc ;;
*" up "*) touch stack; [[ -z "${FAKE_UP_FAILS:-}" ]] || exit 1 ;;
*" down "*) rm -f stack ;;
esac
"""
RUNNER = """#!/usr/bin/env bash
echo "${0##*/} $*" >>calls
"""
FAKES = {"docker": DOCKER, "bun": RUNNER, "bunx": RUNNER, "uv": RUNNER}


def case(script, *commands, files=None, **env):
    return SimpleNamespace(script=script, commands=commands, files=files or {}, env=env)


def config(line, name="playwright.config.ts", **env):
    return case(E2E, ("test",), files={name: line + "\n"}, **env)


RUNNING = {**STACK, "stack": ""}
CASES = {
    # (what happens, script): the same moment in both scripts
    **{
        (moment, script.name): case(script, args, files=files, **env)
        for script, args in ((E2E, ("test",)), (SYSTEM, ()))
        for moment, files, env in (
            ("already there", RUNNING, {}),
            ("started here", STACK, {}),
            ("start fails", STACK, {"FAKE_UP_FAILS": "1"}),
            ("state unknown", RUNNING, {"FAKE_PS_FAILS": "1"}),
        )
    },
    "up then test": case(E2E, ("up",), ("test",), files=STACK),
    "down": case(E2E, ("down",), files=RUNNING),
    "remote E2E_BASE_URL, compose": case(
        E2E, ("test",), files=STACK, E2E_BASE_URL=REMOTE
    ),
    "remote BASE_URL, compose": case(E2E, ("test",), files=STACK, BASE_URL=REMOTE),
    "remote, no compose": case(E2E, ("test",), E2E_BASE_URL=REMOTE),
    "remote, smoke": case(E2E, ("smoke",), E2E_BASE_URL=REMOTE),
    "local, compose": case(
        E2E, ("test",), files=STACK, E2E_BASE_URL="http://localhost:3000"
    ),
    "config: remote": config(f"use: {{ baseURL: '{REMOTE}' }},"),
    "config: remote default": config(
        f'baseURL: process.env.E2E_BASE_URL ?? "{REMOTE}",'
    ),
    "config: remote, cypress": config(
        f"e2e: {{ baseUrl: `{REMOTE}/app` }},", "cypress.config.js"
    ),
    "config: local": config("baseURL: 'http://localhost:3000',"),
    "config: env only": config("baseURL: process.env.E2E_BASE_URL,"),
    "config: comment": config(f"  // baseURL: '{REMOTE}',"),
    "config: remote default, local env": config(
        f'baseURL: process.env.E2E_BASE_URL ?? "{REMOTE}",',
        E2E_BASE_URL="http://127.0.0.1:3000/",
    ),
}
RESULTS = {}


def drive(case):
    """Run the case's commands in a project folder of its own and return what they did."""
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        fakes = project / "fakes"
        fakes.mkdir()
        for name, body in FAKES.items():
            (fakes / name).write_text(body, encoding="utf-8", newline="\n")
            (fakes / name).chmod(0o755)
        for name, text in case.files.items():
            (project / name).write_text(text, encoding="utf-8")
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("E2E_BASE_URL", "BASE_URL", "NODE_ENV")
        }
        env["PATH"] = f"{fakes}{os.pathsep}{env['PATH']}"
        for args in case.commands:
            done = subprocess.run(
                [common.find_bash(), case.script.as_posix(), *args],
                cwd=project,
                env={**env, **case.env},
                capture_output=True,
                text=True,
                timeout=120,
            )
        log = project / "calls"
        calls = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        return SimpleNamespace(
            code=done.returncode,
            err=done.stderr,
            downs=[c for c in calls if c.startswith("docker ") and " down -v" in c],
            docker=[c for c in calls if c.startswith("docker ")],
            tests=[c for c in calls if c.startswith(("bunx ", "uv "))],
            stack=(project / "stack").exists(),
        )


def setUpModule():
    if not common.find_bash():
        raise unittest.SkipTest("bash not found")
    # A run is about 3 s on Windows, nearly all of it process starts, so they go side by side.
    with ThreadPoolExecutor(8) as pool:
        RESULTS.update(zip(CASES, pool.map(drive, CASES.values())))


class StackOwnershipTests(unittest.TestCase):
    """Only a stack the run started is torn down, because `down -v` deletes its volumes."""

    def both(self, moment):
        return [(s.name, RESULTS[moment, s.name]) for s in (E2E, SYSTEM)]

    def test_stack_that_was_there_before_the_run_survives_it(self):
        for name, run in self.both("already there"):
            with self.subTest(name):
                self.assertEqual(run.code, 0, run.err)
                self.assertEqual(len(run.tests), 1)
                self.assertEqual(run.downs, [])
                self.assertTrue(run.stack)

    def test_stack_of_the_scripts_own_up_survives_test(self):
        run = RESULTS["up then test"]
        self.assertEqual(run.code, 0, run.err)
        self.assertEqual(len(run.tests), 1)
        self.assertTrue(run.stack)

    def test_stack_the_run_started_is_torn_down(self):
        for name, run in self.both("started here"):
            with self.subTest(name):
                self.assertEqual(run.code, 0, run.err)
                self.assertEqual(len(run.tests), 1)
                self.assertEqual(len(run.downs), 1)

    def test_start_that_fails_halfway_is_torn_down(self):
        for name, run in self.both("start fails"):
            with self.subTest(name):
                self.assertNotEqual(run.code, 0)
                self.assertEqual(run.tests, [])
                self.assertFalse(run.stack)

    def test_unknown_stack_state_stops_the_run_and_deletes_nothing(self):
        for name, run in self.both("state unknown"):
            with self.subTest(name):
                self.assertNotEqual(run.code, 0)
                self.assertEqual(run.tests, [])
                self.assertTrue(run.stack)

    def test_down_still_tears_down_any_stack(self):
        self.assertEqual(RESULTS["down"].code, 0)
        self.assertFalse(RESULTS["down"].stack)


class LocalTargetTests(unittest.TestCase):
    """The full E2E suite writes data, so it runs against a local target only."""

    def assert_refused(self, *names):
        for name in names:
            with self.subTest(name):
                run = RESULTS[name]
                self.assertEqual(run.code, 3, run.err)
                self.assertIn(REMOTE, run.err)
                self.assertEqual(run.tests, [])
                self.assertEqual(run.docker, [])

    def assert_ran(self, *names):
        for name in names:
            with self.subTest(name):
                self.assertEqual(RESULTS[name].code, 0, RESULTS[name].err)
                self.assertEqual(len(RESULTS[name].tests), 1)

    def test_remote_url_is_refused_with_a_compose_file(self):
        self.assert_refused("remote E2E_BASE_URL, compose", "remote BASE_URL, compose")

    def test_remote_url_is_refused_without_a_compose_file(self):
        self.assert_refused("remote, no compose")

    def test_local_url_runs_with_a_compose_file(self):
        self.assert_ran("local, compose")

    def test_smoke_runs_against_a_remote_url(self):
        self.assert_ran("remote, smoke")

    def test_remote_url_in_the_runner_config_is_refused_when_no_url_is_set(self):
        self.assert_refused(
            "config: remote", "config: remote default", "config: remote, cypress"
        )

    def test_runner_config_that_names_no_remote_target_runs(self):
        self.assert_ran("config: local", "config: env only", "config: comment")

    def test_local_url_wins_over_a_remote_default_in_the_runner_config(self):
        self.assert_ran("config: remote default, local env")


if __name__ == "__main__":
    unittest.main()
