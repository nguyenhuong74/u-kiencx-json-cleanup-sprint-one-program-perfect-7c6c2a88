#!/usr/bin/env python3
"""Write the JSON-cleanup Node.js program to /output/entry.txt.

The entry text is the source code of a Node.js 22 program (standard
library only) that reads a JSON array of objects from stdin, keeps
the first record for each id, sorts the survivors by ascending
numeric id, and writes the resulting JSON array to stdout with
every field preserved.

Set OUTPUT_PATH to write somewhere else. Standard library only;
every run writes exactly the same program.
"""

import os
from pathlib import Path

# The Node.js program, exactly as it will be judged (944 characters,
# within the 1-1000 gate). Raw string: the JS escape '\n' must reach
# the output as two characters, not as a newline.
ENTRY = r"""// JSON cleanup: keep the first record per id, sort by ascending id.
// Node.js 22, standard library only. Reads stdin, writes stdout.
const fs = require('node:fs');

// Read all of stdin synchronously; input is one JSON array.
const records = JSON.parse(fs.readFileSync(0, 'utf8'));

// One pass: a Map indexes the first record seen for each id;
// later duplicates (even with different data) are ignored.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// Sort by numeric id, negatives included. Compare with > and <
// instead of a.id - b.id: that difference can leave the safe
// range, while these comparisons stay exact for safe integers.
const survivors = [...firstById.values()].sort(
  (a, b) => (a.id > b.id) - (a.id < b.id)
);

// Write only the JSON array, every field preserved; [] stays [].
process.stdout.write(JSON.stringify(survivors) + '\n');
"""

# Key tokens that must survive any edit of the program above.
REQUIRED_TOKENS = (
    "require('node:fs')",
    "readFileSync(0, 'utf8')",
    "JSON.parse",
    "new Map()",
    "firstById.has(record.id)",
    "(a.id > b.id) - (a.id < b.id)",
    "JSON.stringify(survivors)",
    "process.stdout.write",
)

# The judged program must write only the JSON array: any logging or
# debug output would corrupt stdout, and stderr noise fails clean
# runs, so reject these tokens outright instead of shipping them.
FORBIDDEN_TOKENS = (
    "console.",
    "process.stderr",
    "process.exit",
    "debugger",
    "require('node:child_process')",
    "require('node:http')",
    "require('node:https')",
    "require('node:net')",
)


def validate(text: str) -> None:
    """Check the entry against the gate before writing anything."""
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry must be 1-1000 characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    text.encode("utf-8")  # raises if not encodable as UTF-8
    for token in REQUIRED_TOKENS:
        if token not in text:
            raise ValueError(f"entry is missing required token: {token}")
    for token in FORBIDDEN_TOKENS:
        if token in text:
            raise ValueError(f"entry contains forbidden token: {token}")
    # Exactly one stdout write, and the pipeline stages must appear
    # in order (read stdin -> dedupe via Map -> sort -> write), so
    # a scrambled edit cannot pass token checks yet break the run.
    if text.count("process.stdout.write") != 1:
        raise ValueError("entry must contain exactly one stdout write")
    stage_positions = [
        text.index("readFileSync(0, 'utf8')"),
        text.index("new Map()"),
        text.index("(a.id > b.id) - (a.id < b.id)"),
        text.index("process.stdout.write"),
    ]
    if stage_positions != sorted(stage_positions):
        raise ValueError("entry stages out of order: read, dedupe, sort, write")
    if not text.endswith("\n"):
        raise ValueError("entry must end with a newline")


def main() -> None:
    validate(ENTRY)
    output_path = Path(os.environ.get("OUTPUT_PATH", "/output/entry.txt"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
