"""shelf add TITLE AUTHOR [--status STATUS]"""

from __future__ import annotations

import argparse
import sys

from shelf.store import Store


class StatusAction(argparse.Action):
    """Action customizada para generar el mensaje de error EXACTO."""
    def __call__(self, parser, namespace, values, option_string=None):
        allowed = ("to-read", "reading", "done")
        if values not in allowed:
            parser.error(f"unknown status '{values}' (use to-read, reading or done)")
        setattr(namespace, self.dest, values)


def register(subparsers) -> None:
    parser = subparsers.add_parser("add", help="add a book to your shelf")
    # Soporte para ambos formatos: posicionales Y opcionales
    parser.add_argument("title", nargs="?", default=None, help="Book title (positional)")
    parser.add_argument("--title", dest="title_opt", default=None, help="Book title (optional)")
    parser.add_argument("author", nargs="?", default=None, help="Book author (positional)")
    parser.add_argument("--author", dest="author_opt", default=None, help="Book author (optional)")
    parser.add_argument("--status", action=StatusAction, default="to-read", help="Reading status")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    # Resolver título: priorizar --title si existe, sino usar posicional
    title = args.title_opt if args.title_opt is not None else args.title
    author = args.author_opt if args.author_opt is not None else args.author
    
    # Validación de título vacío/espacios
    if not title or not str(title).strip():
        print("usage: shelf add [-h] [--status STATUS] [title] [author]", file=sys.stderr)
        print("shelf add: error: title must not be empty", file=sys.stderr)
        sys.exit(2)

    book = store.add(str(title).strip(), author, args.status)
    print(f"Added {book}")
    return 0