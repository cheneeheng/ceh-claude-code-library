#!/usr/bin/env python3
"""Sleep until a night run's next wake, then print the time and what is left.

Run as a background command: its end starts a new turn in the session.

  night-timer.py "<end>" ["<resume>"] [--backup]     times as YYYY-MM-DD HH:MM, local

It ends after 50 minutes, at the end time or at the resume time, whichever is first. The
backup ends after 100 minutes, or 10 minutes after the end or resume time, so that a wake
whose own turn fails is followed by another.
"""

import argparse
import time
from datetime import datetime, timedelta

FORMAT = "%Y-%m-%d %H:%M"
LONGEST = timedelta(minutes=50)
BACKUP_LONGEST = timedelta(minutes=100)
BACKUP_AFTER = timedelta(minutes=10)


def wake_time(now, end, resume=None, backup=False):
    """When to wake. A time already past means at once."""
    target = min(end, resume) if resume else end
    if backup:
        return min(now + BACKUP_LONGEST, target + BACKUP_AFTER)
    return min(now + LONGEST, target)


def parse(text):
    try:
        return datetime.strptime(text, FORMAT)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not YYYY-MM-DD HH:MM") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("end", type=parse, help="when the night run ends")
    parser.add_argument("resume", type=parse, nargs="?", help="when a pause ends")
    parser.add_argument("--backup", action="store_true", help="the second, later timer")
    args = parser.parse_args()

    wake = wake_time(datetime.now(), args.end, args.resume, args.backup)
    # Short sleeps against the wall clock: one long sleep would not count time spent suspended.
    while (left := (wake - datetime.now()).total_seconds()) > 0:
        time.sleep(min(left, 20))

    now = datetime.now()
    minutes = max(0, int((args.end - now).total_seconds() // 60))
    line = f"Night timer: it is {now:{FORMAT}}, the run ends {args.end:{FORMAT}}, {minutes} minutes left."
    if args.resume:
        state = "is over" if now >= args.resume else "goes on"
        line += f" The pause until {args.resume:{FORMAT}} {state}."
    print(line)


if __name__ == "__main__":
    main()
