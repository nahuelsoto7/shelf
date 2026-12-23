import os
import json
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace
from shelf.store import Store


def _shelf(books):
    tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w", encoding="utf-8")
    json.dump(books, tmp)
    tmp.close()
    return tmp.name


def _run_next(store):
    from shelf.commands.next import run
    args = SimpleNamespace()
    buf = __import__("io").StringIO()
    with mock.patch("sys.stdout", buf):
        code = run(args, store)
    return code, buf.getvalue().strip()


class TestNextCommand(unittest.TestCase):
    def setUp(self):
        self.tmps = []

    def tearDown(self):
        for p in self.tmps:
            try:
                os.unlink(p)
            except OSError:
                pass

    def _make(self, books):
        path = _shelf(books)
        self.tmps.append(path)
        return Store(path)

    def test_suggests_reading_when_present(self):
        store = self._make([
            {"id": 1, "title": "Dune", "author": "Frank Herbert", "status": "done", "added_at": "2026-05-04T12:00:00+00:00", "finished_at": "2026-05-30T12:00:00+00:00"},
            {"id": 2, "title": "Kindred", "author": "Octavia E. Butler", "status": "reading", "added_at": "2026-05-04T13:00:00+00:00", "finished_at": None},
            {"id": 3, "title": "Babel", "author": "R. F. Kuang", "status": "to-read", "added_at": "2026-05-01T10:00:00+00:00", "finished_at": None},
        ])
        code, out = _run_next(store)
        self.assertEqual(code, 0)
        self.assertEqual(out, "#2 [reading] Kindred by Octavia E. Butler")

    def test_suggests_oldest_to_read_when_no_reading(self):
        store = self._make([
            {"id": 1, "title": "Dune", "author": "Frank Herbert", "status": "done", "added_at": "2026-05-04T12:00:00+00:00", "finished_at": "2026-05-30T12:00:00+00:00"},
            {"id": 2, "title": "Babel", "author": "R. F. Kuang", "status": "to-read", "added_at": "2026-05-01T10:00:00+00:00", "finished_at": None},
            {"id": 3, "title": "I, Robot", "author": "Isaac Asimov", "status": "to-read", "added_at": "2026-06-01T10:00:00+00:00", "finished_at": None},
        ])
        code, out = _run_next(store)
        self.assertEqual(code, 0)
        self.assertEqual(out, "#2 [to-read] Babel by R. F. Kuang")

    def test_tie_broken_by_lowest_id(self):
        store = self._make([
            {"id": 5, "title": "Earthsea", "author": "Le Guin", "status": "to-read", "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
            {"id": 6, "title": "I, Robot", "author": "Asimov", "status": "to-read", "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
        ])
        code, out = _run_next(store)
        self.assertEqual(code, 0)
        self.assertEqual(out, "#5 [to-read] Earthsea by Le Guin")

    def test_empty_shelf_returns_error(self):
        store = self._make([])
        code, out = _run_next(store)
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
