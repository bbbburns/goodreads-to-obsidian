# Author: Jason Burns
# Purpose: Flatten nested YAML frontmatter (Obsidian Properties)

"""
Given a folder of markdown files with YAML frontmatter in this format:
---
series:
   series_name: "Name Value"
   series_num: 1
---

Modify the folder of files in place so the frontmatter is flattened to:

---
series_name: "Name Value"
series_num: 1
---

Retain series_name and series_num values.

BIG WARNING!!

This will modify the markdown files in the folder.
Please make sure all the book files are in a single folder, with no other files in that folder.

Only the series lines change. This edits the text and doesn't use a YAML library, because
rewriting all of the frontmatter with one turned some ISBNs into different numbers.
"""

import re
from pathlib import Path

FRONTMATTER = re.compile(r"---\r?\n.*?\n---[ \t]*(?=\r?\n|$)", re.DOTALL)
# a bare "series:" line and the indented lines below it
SERIES_BLOCK = re.compile(r"^series:[ \t]*\r?\n((?:[ \t]+\S.*\n)+)", re.MULTILINE)


def flatten_series(text):
    """Return the note text with a flat series, and a problem description (or None)."""
    match = FRONTMATTER.match(text)
    if not match:
        return text, "no frontmatter"
    front = match.group()
    if not re.search(r"^series:", front, re.MULTILINE):
        return text, None

    block = SERIES_BLOCK.search(front)
    if not block:
        return text, "series: isn't in the nested format"
    lines = [line.lstrip() for line in block.group(1).splitlines(keepends=True)]
    keys = [line.partition(":")[0] for line in lines]
    if sorted(keys) != ["series_name", "series_num"]:
        return text, "series: has unexpected lines below it"
    if re.search(r"^series_(name|num):", front, re.MULTILINE):
        return text, "already has a flat series_name or series_num as well"

    front = front[: block.start()] + "".join(lines) + front[block.end() :]
    return front + text[match.end() :], None


def process_markdown_files(directory):
    """Process all markdown files in the specified directory."""
    changed = 0
    for path in sorted(Path(directory).glob("*.md")):
        # bytes, so the line endings stay as they are
        text = path.read_bytes().decode("utf-8")
        new_text, problem = flatten_series(text)
        if problem:
            print(f"Skipping {path.name}: {problem}")
        elif new_text != text:
            path.write_bytes(new_text.encode("utf-8"))
            print(f"Flattened {path.name}")
            changed += 1
    print(f"Changed {changed} files.")


if __name__ == "__main__":
    # Specify the directory containing markdown files
    directory_path = input("Enter the directory path containing markdown files: ")
    process_markdown_files(directory_path)
