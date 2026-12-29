# Author: Jason Burns
# Purpose: Repair ISBN-10 values damaged by an old import, flattening, or Obsidian

"""
The damage this can repair, using the book's ISBN-13 to work out the right ISBN-10:
  0439227151 -> 439227151    leading zeros dropped (Obsidian, when the value has no quotes)
  194175841X -> 194175841    X dropped (older csv-to-md.py)
  0316253014 -> 54089228     read as an octal number (older flatten-series.py)

Only the isbn line changes. Correct values that Obsidian would damage later get quotes.
Blank ISBNs stay blank, and any other mismatch is reported and left alone.
"""

import argparse
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"---\r?\n.*?\n---[ \t]*(?=\r?\n|$)", re.DOTALL)
ISBN_LINE = re.compile(r"^(isbn:[ \t]*)([^\r\n]*?)([ \t]*)(?=\r?$)", re.MULTILINE)
ISBN13_LINE = re.compile(r"^isbn13:[ \t]*([^\r\n]*?)[ \t]*\r?$", re.MULTILINE)


def isbn10_from_13(isbn13):
    """Return the ISBN-10 for a valid 978 ISBN-13, or None if there isn't one."""
    digits = re.sub(r"[\s-]", "", isbn13)
    if not re.fullmatch(r"978[0-9]{10}", digits):
        return None
    if sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(digits)) % 10:
        return None
    body = digits[3:12]
    check = -sum(int(d) * (10 - i) for i, d in enumerate(body)) % 11
    return body + ("X" if check == 10 else str(check))


def find_damage(value, isbn10):
    """Say how value was damaged. None means it doesn't look like damage we know."""
    digits = isbn10.rstrip("X")
    lost_x = " and X dropped" if digits != isbn10 else ""
    if value == digits:
        return "X dropped"
    if value in (isbn10.lstrip("0"), digits.lstrip("0")):
        return "leading zeros dropped" + ("" if value.endswith("X") else lost_x)
    if re.fullmatch(r"0[0-7]+", digits) and value == str(int(digits, 8)):
        return "read as octal" + lost_x
    return None


def repair(text):
    """Return the note text with a repaired isbn, and a message (or None)."""
    front = FRONTMATTER.match(text)
    if not front:
        return text, None
    isbn = ISBN_LINE.search(front.group())
    isbn13 = ISBN13_LINE.search(front.group())
    if not isbn or not isbn13:
        return text, None

    raw = isbn.group(2)
    value = raw.strip("\"'")
    isbn10 = isbn10_from_13(isbn13.group(1).strip("\"'"))
    if value in ("", "null") or not isbn10:
        return text, None

    if value == isbn10:
        if raw != value or not re.fullmatch(r"0[0-9]+", value):
            return text, None
        reason = "needs quotes"
    else:
        reason = find_damage(value, isbn10)
        if not reason:
            return text, f"LEFT ALONE: {value} doesn't match {isbn10}, worked out from the ISBN-13"

    new_text = text[: isbn.start(2)] + f'"{isbn10}"' + text[isbn.end(2) :]
    return new_text, f'{raw} -> "{isbn10}" ({reason})'


def main():
    parser = argparse.ArgumentParser(description="Repair damaged ISBN-10 values in book notes.")
    parser.add_argument("directory", help="Folder of book notes")
    parser.add_argument("--write", action="store_true", help="Change the files. Without this, only list the changes.")
    args = parser.parse_args()

    directory = Path(args.directory)
    if not directory.is_dir():
        print(f"Not a folder: {directory}")
        return 1

    changed = 0
    for path in sorted(directory.glob("*.md")):
        # bytes, so the line endings stay as they are
        text = path.read_bytes().decode("utf-8")
        new_text, message = repair(text)
        if message:
            print(f"{path.name}: {message}")
        if new_text != text:
            changed += 1
            if args.write:
                path.write_bytes(new_text.encode("utf-8"))
    print(f"{'Changed' if args.write else 'Would change'} {changed} files.")


if __name__ == "__main__":
    sys.exit(main())
