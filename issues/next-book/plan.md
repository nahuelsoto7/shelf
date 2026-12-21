\# next-book



\## 1. My rule

If there is a book in "reading", suggest that one. Otherwise, suggest the "to-read" book with the oldest added\_at. Ties broken by lowest id (insertion order). Re-reads (duplicate title+author with status to-read) count as separate books.



\## 2. The alternative I rejected

Suggesting the book with the oldest added\_at regardless of status. Rejected because the reader said: "If I have a book started, I want it to tell me that one. I don't start another while one is half read."



\## 3. What it should answer (written before building)

With reader-shelf.json:

\- Today: "#2 \[reading] Kindred by Octavia E. Butler"

\- After finish 2: "#5 \[to-read] A Wizard of Earthsea by Ursula K. Le Guin"

\- After finish 5: "#6 \[to-read] I, Robot by Isaac Asimov"



\## 4. What came out

(paste after verification)

