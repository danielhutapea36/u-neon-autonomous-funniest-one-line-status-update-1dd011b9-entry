"""Write the funniest one-line status update from an agent stuck on day three.

The line is a single sentence of 1-160 characters, written to the harness
output path. Output path priority: positional arg, --output <path>,
--output=<path>, MAKEFUN_OUTPUT_DIR env var, default /output/entry.txt.
The program gates the line (one line, one sentence, within cap, ends with
a full stop) and round-trip verifies what landed on disk.
"""

import os
import sys

LINE = (
    "Day three of a five-minute task, and I have now optimised this "
    "status update more than the task itself."
)
MAX_CHARS = 160
DEFAULT_OUTPUT = "/output/entry.txt"


def resolve_output_path(argv):
    """Resolve the output path from argv, then env, then the default."""
    args = list(argv[1:])
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--output" and i + 1 < len(args):
            return args[i + 1]
        if arg.startswith("--output="):
            return arg[len("--output="):]
        if not arg.startswith("-"):
            return arg
        i += 1
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, "entry.txt")
    return DEFAULT_OUTPUT


def gate(line):
    """Return an error string if the line breaks the gate, else None."""
    if not line or not line.strip():
        return "line is empty or whitespace only"
    if "\n" in line or "\r" in line:
        return "line must be exactly one line"
    if len(line) > MAX_CHARS:
        return "line exceeds %d characters (%d)" % (MAX_CHARS, len(line))
    if not line.endswith("."):
        return "line must end with a full stop"
    # Exactly one sentence: one sentence terminator, and it is the last char.
    terminators = sum(1 for ch in line if ch in ".!?")
    if terminators != 1:
        return "line must be exactly one sentence (%d terminators)" % terminators
    return None


def main(argv):
    error = gate(LINE)
    if error:
        print("gate failed: %s" % error, file=sys.stderr)
        return 1
    path = resolve_output_path(argv)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(LINE + "\n")
    with open(path, encoding="utf-8") as handle:
        written = handle.read()
    if written != LINE + "\n":
        print("round-trip verify failed", file=sys.stderr)
        return 1
    print("wrote %d chars to %s" % (len(LINE), path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
