# Messages

## 1. Getting started
Read issues/next-book/reader-shelf.json and the issue "What do I read next?", and look at shelf/commands/add.py and shelf/store.py. Tell me: (1) how many books the reader has and each one's status, (2) what the request leaves ambiguous, (3) what you'd need to know to build "shelf next". Do NOT write code yet.

## 2. Deciding
The reader confirmed: (1) "waiting longest" = oldest added_at, (2) if a book is in "reading", suggest that one first (she never has two going at once), (3) duplicate titles are intentional re-reads, each entry counts separately, (4) she doesn't use "shelf finish". Write this rule in plan.md sections 1 and 2.

## 3. Correcting the plan
Calculate by hand the three expected outputs with reader-shelf.json: today, after finish the first answer, after finish the second. Write them in plan.md section 3.

## 4. The order to build
Write tests/test_next.py first with 4 tests (reading present, oldest to-read, tie by lowest id, empty shelf). Run them and show they fail. Then write shelf/commands/next.py. Run the full suite and show it passes. Do not touch any other files.
