#!/usr/bin/env python3
"""Time a command over several runs and print the numbers of one perf-report attempt.

Usage:
    python3 time-command.py [--runs N] [--warmup N] [--unit ms|s] -- <command> [args]

Runs the command --warmup times (default 1) untimed, then --runs times (default 10), and prints each
time, then the unit, the spread, the median, the lowest and the highest. The command runs without a
shell, with no input, and its output is thrown away. For a pipe, pass `-- bash -c '<pipe>'`.

Exit 0: measured. Exit 1: the command cannot start, or a run failed, with the reason. Exit 2: wrong
arguments.

Requires: Python 3.7+, stdlib only.
"""

import argparse
import shutil
import statistics
import subprocess
import sys
import time

UNITS = {"ms": (1000, 1), "s": (1, 3)}  # factor from seconds, decimals


def main(args):
    split = args.index("--") if "--" in args else len(args)
    parser = argparse.ArgumentParser(
        usage="time-command.py [--runs N] [--warmup N] [--unit ms|s] -- <command> [args]"
    )
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--unit", choices=UNITS, default="ms")
    options = parser.parse_args(args[:split])
    command = args[split + 1 :]
    if not command:
        parser.error("no command after --")
    if options.runs < 2 or options.warmup < 0:
        parser.error("--runs must be 2 or more, and --warmup 0 or more")
    # On Windows a bare name such as npm is a .cmd file, which only its full name starts.
    program = shutil.which(command[0])
    if not program:
        print(f"Command not found: {command[0]}", file=sys.stderr)
        return 1

    factor, decimals = UNITS[options.unit]
    times = []
    for number in range(1 - options.warmup, options.runs + 1):
        start = time.perf_counter()
        done = subprocess.run(
            [program, *command[1:]],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        seconds = time.perf_counter() - start
        if done.returncode:
            error = done.stderr.decode("utf-8", "replace").strip()[-2000:]
            print(f"A run exited {done.returncode}:\n{error}", file=sys.stderr)
            return 1
        if number > 0:
            times.append(seconds * factor)
            print(f"run {number}: {times[-1]:.{decimals}f}", flush=True)

    print(f"unit: {options.unit}\nspread: range")
    for name, value in (
        ("median", statistics.median(times)),
        ("low", min(times)),
        ("high", max(times)),
    ):
        print(f"{name}: {value:.{decimals}f}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as e:
        print(e, file=sys.stderr)
        sys.exit(1)
