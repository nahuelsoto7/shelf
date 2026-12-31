from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())
    def test_add_rejects_empty_title(self):
        result = self.shelf("add", "--title", "", "--author", "Test")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertIn("shelf add: error: title must not be empty", result.stderr)

    def test_add_rejects_whitespace_title(self):
        result = self.shelf("add", "--title", "   ", "--author", "Test")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertIn("shelf add: error: title must not be empty", result.stderr)

    def test_add_rejects_unknown_status(self):
        result = self.shelf("add", "--title", "Dune", "--author", "Herbert", "--status", "finished")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertIn("shelf add: error: unknown status 'finished' (use to-read, reading or done)", result.stderr)


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])

    def test_list_filters_by_status_and_keeps_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Parable of the Sower", "Octavia E. Butler", "--status", "done")
        self.shelf("add", "The Dispossessed", "Ursula K. Le Guin", "--status", "reading")

        reading = self.shelf("list", "--status", "reading")
        to_read = self.shelf("list", "--status", "to-read")
        done = self.shelf("list", "--status", "done")

        self.assertEqual(reading.returncode, 0, reading.stderr)
        self.assertEqual(reading.stdout.splitlines(), [
            "#2 [reading] Kindred by Octavia E. Butler",
            "#4 [reading] The Dispossessed by Ursula K. Le Guin",
        ])
        self.assertEqual(to_read.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
        ])
        self.assertEqual(done.stdout.splitlines(), [
            "#3 [done] Parable of the Sower by Octavia E. Butler",
        ])

    def test_no_matching_status_names_the_requested_status(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status reading.\n")

    def test_an_empty_shelf_with_a_status_still_reports_no_matches(self):
        result = self.shelf("list", "--status", "done")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done.\n")

    def test_an_invalid_status_exits_with_the_valid_values(self):
        result = self.shelf("list", "--status", "abandoned")

        self.assertEqual(result.returncode, 2)
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class ImportCommandTest(ShelfTestCase):
    def write_csv(self, text: str) -> str:
        path = self.home / "books.csv"
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_import_adds_books_from_a_title_author_csv(self):
        path = self.write_csv(
            "title,author\n"
            "Dune,Frank Herbert\n"
            "Kindred,Octavia E. Butler\n"
        )

        result = self.shelf("import", path)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #1 [to-read] Dune by Frank Herbert",
            "Added #2 [to-read] Kindred by Octavia E. Butler",
        ])

    def test_import_adds_only_books_that_are_new(self):
        self.shelf("add", "Dune", "Frank Herbert")
        path = self.write_csv(
            "title,author\n"
            "Dune,Frank Herbert\n"
            "Neverwhere,Neil Gaiman\n"
            "Neverwhere,Neil Gaiman\n"
        )

        result = self.shelf("import", path)
        listed = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
                        "Already on shelf: Dune by Frank Herbert",
                        "Added #2 [to-read] Neverwhere by Neil Gaiman",
                                    "Already on shelf: Neverwhere by Neil Gaiman",
        ])
        self.assertEqual(listed.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [to-read] Neverwhere by Neil Gaiman",
        ])

    def test_import_rejects_a_header_other_than_title_author(self):
        path = self.write_csv("name,writer\nDune,Frank Herbert\n")

        result = self.shelf("import", path)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: CSV header must be title,author\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
