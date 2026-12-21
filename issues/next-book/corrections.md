# Corrections log

## 1. Shelf file incomplete
- Stage: setup
- Cause: I saved only the first 4 books I saw, without scrolling the full JSON.
- Prevention: always verify the file with a count (Select-String '"id":') before trusting it.

## 2. Rule for "reading" books was guessed, not asked
- Stage: discuss
- Cause: the issue only said "the one waiting the longest"; it did not say what to do with a half-read book.
- Prevention: ask the reader before coding. She said: if a book is in "reading", suggest that one.

## 3. Tie among five books added the same day
- Stage: plan
- Cause: ids 5-9 share the exact added_at timestamp; the reader never defined a tie-breaker.
- Prevention: pick a deterministic rule (lowest id = insertion order) and document it in plan.md.

## 4. Duplicate titles are intentional, not a bug
- Stage: explore
- Cause: Earthsea and Piranesi appear twice (done + to-read). First instinct was to deduplicate.
- Prevention: ask the reader. They are re-reads; each entry counts as its own book.
