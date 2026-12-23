from datetime import datetime, timezone

from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="suggest what to read next")
    parser.set_defaults(handler=run)


def run(args, store: Store) -> int:
    books = store.load()
    reading = [b for b in books if b.status == "reading"]
    if reading:
        book = reading[0]
        print(f"#{book.id} [{book.status}] {book.title} by {book.author}")
        return 0

    to_read = [b for b in books if b.status == "to-read"]
    if not to_read:
        print("No books to read.", flush=True)
        return 1

    def parse_added(b):
        return datetime.fromisoformat(b.added_at)

    to_read.sort(key=lambda b: (parse_added(b), b.id))
    book = to_read[0]
    print(f"#{book.id} [{book.status}] {book.title} by {book.author}")
    return 0
