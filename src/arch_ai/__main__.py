"""Command line: add input to the queue or take the next item."""
import argparse
import sys

from .queue import InputQueue
from .validation import InputError, read_input_file, validate_json, validate_text


def main(argv=None):
    parser = argparse.ArgumentParser(prog="arch_ai")
    parser.add_argument("--db", default="arch_ai.db", help="queue database file")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("text", "json", "file"):
        commands.add_parser(name).add_argument("value")
    commands.add_parser("next")
    commands.add_parser("recover")
    args = parser.parse_args(argv)

    try:
        if args.command == "text":
            item = ("text", validate_text(args.value))
        elif args.command == "json":
            item = ("json", validate_json(args.value))
        elif args.command == "file":
            item = read_input_file(args.value)
    except InputError as error:
        print(f"Rejected: {error}", file=sys.stderr)
        return 1

    queue = InputQueue(args.db)
    try:
        if args.command == "next":
            row = queue.claim()
            if row is None:
                print("Queue is empty")
            else:
                print(f"#{row[0]} [{row[1]}] {row[2]!r}")
                queue.done(row[0])
        elif args.command == "recover":
            print(f"Recovered: {queue.recover()}")
        else:
            print(f"Accepted: #{queue.add(*item)}")
    finally:
        queue.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
