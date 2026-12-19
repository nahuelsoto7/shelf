# Import books from a CSV

Command: `python3 -m shelf import FILE`

`books.csv` has a `title,author` header. Five title-and-author pairs appear once. `A Wizard of Earthsea` by Ursula K. Le Guin and `Kindred` by Octavia E. Butler each appear again later in the file. A duplicate is an exact match on both strings, including a book added earlier in the same import.

`shelf add` always appends a new id. Import should not.

## Decision

When a row is already on the shelf, skip it and print `Already on shelf: TITLE by AUTHOR`.

A reader does not need two entries for the same book, and should still see that the row was skipped.

Other options considered:

- Add another copy, same as `shelf add`. Same title and author, new id, status `to-read`. Fits if a second entry is meaningful and both commands should follow one rule. On this file, Kindred and Earthsea would each be stored twice.
- Stop with an error and leave the shelf unchanged. The first duplicate is bad input, and the command names the title and author that collided. On this file, that collision is the second Earthsea row.

## Tasks

1. **Finished.** Read the CSV header (`title,author`) and import books that are new to Shelf. Committed as `cfc2053`.
   - The header must be exactly `title,author`.
   - Each new book is stored like `shelf add`: the next id, status `to-read`, and a line `Added #1 [to-read] Dune by Frank Herbert`.
   - A title and author already on the shelf are not added again. The skip message is task 2, so those rows currently produce no line.

2. **Not started.** When a row's exact title and author are already on the shelf, skip it and print `Already on shelf: TITLE by AUTHOR`.
