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


def main() -> None:
    validate(ENTRY)
    output_path = Path(os.environ.get("OUTPUT_PATH", "/output/entry.txt"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
