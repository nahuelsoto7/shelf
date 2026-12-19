"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from shelf.store import ShelfError, Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="import books from a CSV file")
    parser.add_argument("path", metavar="FILE", help="CSV file with a title,author header")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    path = Path(args.path)
    try:
        handle = path.open(newline="", encoding="utf-8")
    except FileNotFoundError as error:
        raise ShelfError(f"no such file: {path}") from error

    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["title", "author"]:
            raise ShelfError("CSV header must be title,author")
        known = {(book.title, book.author) for book in store.load()}
        for row in reader:
            key = (row["title"], row["author"])
            if key in known:
                print(f"Already on shelf: {key[0]} by {key[1]}")
                continue
            book = store.add(*key)
            known.add(key)
            print(f"Added {book}")
    return 0
