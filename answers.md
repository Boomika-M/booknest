# BookNest - Answers

All names, emails and figures are synthetic. Outputs below were produced by running the code in this repository.

# Overview

This report explains how I built BookNest, a small library system, in four parts: the SQL database (Part A), the Python object model (Part B), the data structures and algorithms toolkit (Part C) and the connection between Python and the database (Part D). Under each question I explain what I did in my own words and show the output. All names, emails and figures are synthetic.

I worked in small steps and committed after each one, so the GitHub history shows the order in which I built things: database first, then the OOP model, then the DSA functions, then the database layer.

**Self-check results:** three actions fail in booknest.py, total fines are Rs.26, six Book objects are created, ISBN-1008 is found at index 7 in 2 steps, count_books gives 38, sum_of_digits(2026) gives 10, and returning L02 and L05 gives fines of Rs.55 and Rs.12. Every one of these matched when I ran the code.


# Part A: Database (SQL) - 25 marks


## A1. Normalisation and denormalisation (3 marks)

The old sheet has one row per member, and the "Books borrowed" cell packs several books into one cell with six facts each. I fixed that in three steps.

**1NF - problem removed: many values in one cell (a repeating group).** A table is in 1NF when every cell holds one value. I gave every loan its own row, so Anitha now has two rows, one for Python Crash Path and one for The Silent River. The columns are member name, email, type, title, author, genre, price, loan date and due date, and a row is identified by email + title + loan date.

**2NF - problem removed: partial dependency.** Some columns depended on only part of that key. Name and type depend only on the email, and author, genre and price depend only on the book. They were being repeated on every loan (Anitha's name appears twice). I split the table into members(email, name, type), books(title, author, genre, price) and loans(email, title, loan date, due date).

**3NF - problem removed: transitive dependency.** A non-key column should not depend on another non-key column. A member's type decides the borrow limit and the fine per day, so those rules should live in one place (a small member_types table) and not be repeated against each member. I also replaced email and title as keys with short ids, member_id and book_id, because ids are easier to join on and do not change if a title is corrected. In my final schema I kept genre and member_type as plain columns, since they carry nothing extra in this data, and the borrow limits and fines live in the Python classes.

**When I would denormalise:** for an overdue-notice screen that the librarian opens all day, I could copy the member name and book title into each loan row so the screen needs no joins and loads faster. The risk is that the same fact is now stored in two places. If a member's name is corrected, the old copies still show the wrong name unless every copy is updated, so the data can disagree with itself, and it also takes more space.


## A2. ER diagram (2 marks)

![BookNest ER diagram](er_diagram.png)

There are three tables. members has primary key member_id, books has primary key book_id, and loans has primary key loan_id with two foreign keys, member_id and book_id. One member can have many loans and one book can be lent many times, but each loan belongs to exactly one member and exactly one book, so members to loans is one-to-many and books to loans is one-to-many. Between themselves members and books are many-to-many, and loans is the table that breaks that into two simple links.

loan_date, due_date and fine sit in loans because they describe one event: one member taking one book on one day. They cannot sit in members, because Anitha has many loans with different dates, and they cannot sit in books, because a book is lent again and again. Even the same member borrowing the same book twice gets new dates and a new fine each time.


## A3. DDL and data (3 marks)

I used TEXT for ids, names and dates (SQLite has no real date type, and text in YYYY-MM-DD form sorts in the correct order), REAL for price and INTEGER for counts and fines. Every table has a primary key, loans has foreign keys to books and members, and everything is NOT NULL except return_date, where NULL means the book has not come back yet. isbn and email are UNIQUE. The CHECK rules are price > 0, member_type only Student or Staff, and available between 0 and copies. That last one is written at table level because it compares two columns. I also turn on PRAGMA foreign_keys, because SQLite ignores foreign keys unless asked.

```
Row counts after loading schema.sql:  books = 10, members = 6, loans = 12
```


## A4. Filtering (4 marks)

**(a)** I used genre = Fiction with BETWEEN 300 AND 400 (BETWEEN includes both ends) and ORDER BY price DESC. Monsoon Letters at 299 is left out because it is under 300.

```
title | price
Never Odd or Even | 380
The Silent River | 350
Hill Station Tales | 310
```

**(b)** LIKE '%Python%' matches any title with the word Python anywhere in it. The % sign means "any characters".

```
title | author
Python Crash Path | R. Menon
Python for Data | M. Khan
```

**(c)** IN covers the two cities, and BETWEEN '2025-01-01' AND '2025-12-31' covers the whole of 2025. Bharath is from Madurai but joined in 2024 and Faizal is from Madurai but joined in 2026, so only Anitha and Celina qualify.

```
member_id | name | city | join_date
M101 | Anitha R | Chennai | 2025-06-10
M103 | Celina D | Chennai | 2025-01-15
```

**(d)** ORDER BY price DESC with LIMIT 3 keeps only the top three.

```
title | price
Algorithms Made Easy | 650
Python for Data | 600
Python Crash Path | 550
```


## A5. Joins (3 marks)

**(a)** I joined loans with books and members and kept only rows where return_date IS NULL, which means the book has not been returned. Seven books are out, and the earliest due date is The Silent River with Anitha on 2026-12-04.

```
name | title | due_date
Anitha R | The Silent River | 2026-12-04
Bharath K | Learning SQL Fast | 2026-12-09
Anitha R | Algorithms Made Easy | 2026-12-15
Celina D | Monsoon Letters | 2026-12-16
Dinesh M | The Silent River | 2026-12-17
Eswari P | Python Crash Path | 2026-12-19
Anitha R | Python for Data | 2026-12-22
```

**(b)** A LEFT JOIN keeps every book, and a book that was never lent gets NULL in the loan columns. WHERE loan_id IS NULL keeps just those. Only Hill Station Tales has never been borrowed.

```
book_id | title
B10 | Hill Station Tales
```

**(c)** A RIGHT JOIN from loans to members keeps every member even when they have no loans. COUNT(l.loan_id) counts only real loans, so Faizal shows 0. RIGHT JOIN needs SQLite 3.39 or newer; on an older version, swap the two tables and use LEFT JOIN.

```
member_id | name | total_loans
M101 | Anitha R | 4
M102 | Bharath K | 2
M103 | Celina D | 2
M104 | Dinesh M | 2
M105 | Eswari P | 2
M106 | Faizal A | 0
```

**(d)** A FULL OUTER JOIN of books and loans returns every matching book-and-loan pair (12 rows, one per loan), plus any book with no loan with NULLs on the loan side, plus any loan with no book with NULLs on the book side. Here only Hill Station Tales has no loan, and no loan can exist without a book because of the foreign key, so the result would be 13 rows.


## A6. Aggregations (3 marks)

**(a)** I grouped loans by member and used HAVING COUNT(*) >= 3. HAVING filters groups after they are counted, which WHERE cannot do. Only Anitha R qualifies, with 4 loans.

```
name | total_loans
Anitha R | 4
```

**(b)** I joined loans to books and grouped by genre. All the fines so far come from Data books: 4 loans, Rs.46 in total, highest Rs.30. Fiction and Programming have 4 loans each and no fines.

```
genre | loans | total_fines | highest_fine
Data | 4 | 46 | 30
Fiction | 4 | 0 | 0
Programming | 4 | 0 | 0
```

**(c)** ROUND(AVG(price), 1) gives the average to one decimal place, with MIN and MAX beside it for each genre.

```
genre | avg_price | min_price | max_price
Data | 513.3 | 420.0 | 600.0
Fiction | 334.8 | 299.0 | 380.0
Programming | 560.0 | 480.0 | 650.0
```


## A7. Subqueries (2 marks)

**(a)** The inner query works out the average book price, which is 455.9, and the outer query returns the books above it.

```
title | price
Learning SQL Fast | 480
Cloud Basics | 520
Python Crash Path | 550
Python for Data | 600
Algorithms Made Easy | 650
```

**(b)** The inner query finds member ids that have a loan which is not returned and was due before 2026-12-15. Those are L02 and L05. The outer query turns the ids into names. L03 is due exactly on the 15th, so it is not overdue yet.

```
name
Anitha R
Bharath K
```


## A8. DML and transactions (3 marks)

Anitha is a student, L02 was due on 2026-12-04 and she returned it on 2026-12-15. That is 11 days late, and 11 x Rs.5 = Rs.55. In one transaction I set return_date and fine on the loan and added one to the book's available count, then committed. Before the commit L02 had no return date, a fine of 0, and B03 had 1 copy available. After the commit L02 shows 2026-12-15 with a fine of 55, and B03 has 2 available.

```
Before (L02 and its book B03):
loan_id | return_date | fine | book_id | copies | available
L02 | NULL | 0 | B03 | 3 | 1

After COMMIT:
L02 | 2026-12-15 | 55 | B03 | 3 | 2

B02 before the rollback transaction:   B02 | copies 1 | available 1
B02 after ROLLBACK:                    B02 | copies 1 | available 1  (unchanged)
```

For the second transaction I reduced the available count of B02 by one inside BEGIN and then ran ROLLBACK. Reading the row again shows available = 1, the same as before, so nothing changed.

**ACID with this example.** Atomicity: the loan update and the stock update happen together or not at all, so we never end up with a returned loan whose copy is missing from the shelf. Consistency: the database goes from one valid state to another, and rules such as available not above copies and fine not below 0 still hold. Isolation: another librarian working at the same moment cannot see the half-finished state where the loan is returned but the copy has not been added back. Durability: once COMMIT succeeds, the change survives even if the computer crashes right after.


## A9. Indexes (2 marks)

Before the index, SQLite reports SCAN loans, which means it reads every row to find member M101. After I created idx_loans_member on loans(member_id), it reports SEARCH loans USING INDEX, which means it jumps straight to the matching rows.

**Plan before:** SCAN loans

**Plan after:** SEARCH loans USING INDEX idx_loans_member (member_id=?)

**When an index is not a good idea:** on a very small table like this one (12 rows) a full scan is already instant, so the index only adds work. It is also a poor choice on a column with only a few different values, such as member_type, and on a table that is written to constantly, because every insert, update and delete must also update the index.


# Part B: Python + OOP - 30 marks


## B1. Setup and basics (3 marks)

The README lists the exact commands to create and activate the virtual environment, install from requirements.txt and run each file. The project uses only the standard library, so requirements.txt contains just a comment. The code uses four-space indentation, f-strings and names that say what they are.


## B2. Classes, objects and __init__ (6 marks)

Book is built with __init__ and self. Each book has its own instance attributes (isbn, title, author, genre, price). total_books is a class attribute, so there is one counter shared by all books, and __init__ adds one to it with Book.total_books += 1. I used all three access levels: public names like title, protected names with one underscore (_copies and _available, meant for use inside the class family), and a private name with two underscores (__loans in Member), which Python renames behind the scenes. The program creates 6 Book objects in total: the 5 catalogue books plus one zero-copy book used to test the setter.


## B3. Inheritance and polymorphism (6 marks)

Member is an abstract class. StudentMember (limit 3, Rs.5 a day) and StaffMember (limit 5, Rs.2 a day) inherit from it and override borrow_limit and fine_per_day. StaffMember.describe() calls super().describe() and then adds its own text, so it reuses the parent's work. print_report uses duck typing: it does not check what kind of object it gets, it only calls describe(), so the same function prints books and members.


## B4. Encapsulation and abstraction (5 marks)

available is a property. Its setter raises ValueError when the value is below 0 or above the number of copies, and I tested this by setting available = 2 on a book with 0 copies and catching the error. The member's list of books is private, and the loans property returns a copy of it, so outside code can read the loans but cannot change the real list. Member inherits from ABC with abstract members, so trying to create a plain Member directly raises a TypeError.


## B5. Collections, comprehensions and exceptions (5 marks)

The library keeps books in a dict by isbn and members in a dict by id. The actions list is unpacked with kind, member_id, isbn, *extra, so the optional days-late number lands in extra. genre_titles() uses a set comprehension to find the genres and a dict comprehension to build each genre's title list. There are three custom errors (BookUnavailableError, BorrowLimitError, MemberNotFoundError) that all inherit from LibraryError. The loop uses try, except and finally, so a failed action is reported and the program carries on. Exactly three actions fail: Monsoon Letters has no copy left for Bharath, Anitha is already at her limit of 3 books, and M999 does not exist.


## B6. Pythonic essentials (3 marks)

add_books(*books) takes any number of books with *args, and add_member(member, **details) uses **kwargs to attach extra details such as city. filter with a lambda finds the books under Rs.400 and map with a lambda adds 10% GST to the prices. The log_action decorator prints a [LOG] line before borrow and give_back, and uses functools.wraps so the function name is kept. books_on_loan is a generator that yields one (member, title) pair at a time.

```
== Validated setter ==
  Caught: available must be between 0 and 0, not 2

== Processing actions ==
-> borrow M101 ISBN-1001
[LOG] borrow called
   done
   (action finished)
-> borrow M101 ISBN-1005
[LOG] borrow called
   done
   (action finished)
-> borrow M102 ISBN-1005
[LOG] borrow called
   FAILED: 'Monsoon Letters' has no copy on the shelf
   (action finished)
-> borrow M101 ISBN-1003
[LOG] borrow called
   done
   (action finished)
-> borrow M101 ISBN-1004
[LOG] borrow called
   FAILED: Anitha R already has 3 books
   (action finished)
-> borrow M999 ISBN-1002
[LOG] borrow called
   FAILED: no member with id M999
   (action finished)
-> return M101 ISBN-1005
[LOG] give_back called
   returned, fine Rs.20
   (action finished)
-> borrow M102 ISBN-1005
[LOG] borrow called
   done
   (action finished)
-> return M102 ISBN-1005
[LOG] give_back called
   returned, fine Rs.6
   (action finished)

Failed actions: 3

== Reports (same function, two kinds of object) ==
Books:
  Python Crash Path by R. Menon [Programming] Rs.550 - 1/2 on shelf
  Data Stories by A. Iyer [Data] Rs.420 - 1/1 on shelf
  The Silent River by K. Das [Fiction] Rs.350 - 2/3 on shelf
  Learning SQL Fast by R. Menon [Programming] Rs.480 - 2/2 on shelf
  Monsoon Letters by S. Rao [Fiction] Rs.299 - 1/1 on shelf
Members:
  M101 Anitha R (StudentMember) - 2/3 books
  M102 Bharath K (StaffMember) - 0/5 books | staff: higher limit, lower fine

== Books on loan ==
  Anitha R: Python Crash Path
  Anitha R: The Silent River

== Titles by genre ==
  Data: ['Data Stories']
  Fiction: ['The Silent River', 'Monsoon Letters']
  Programming: ['Python Crash Path', 'Learning SQL Fast']

== Books under Rs.400 ==
   ['The Silent River', 'Monsoon Letters']

== Prices with 10% GST ==
  Python Crash Path: Rs.605.0
  Data Stories: Rs.462.0
  The Silent River: Rs.385.0
  Learning SQL Fast: Rs.528.0
  Monsoon Letters: Rs.328.9

Total fines collected: Rs.26
Total Book objects created: 6
```


## B7. SOLID and private attributes (2 marks)

**Single Responsibility:** each class has one job. Book only knows about a book, Member only about borrowing and fines, Library only about holding the collections and coordinating, and print_report only prints. When fines need to change, I only touch the member classes.

**Open/Closed:** the code is open for extension but closed for changes. If the library adds a GuestMember, I write one new subclass with its own borrow_limit and fine_per_day, and Library and Member.borrow need no edits at all.

**Why Python has no true private attributes:** Python trusts the programmer instead of locking things away. A name with two underscores is only renamed to _Member__loans, so it can still be reached if someone really wants to, and a single underscore is just a polite "please do not touch".


# Part C: Data Structures & Algorithms - 25 marks


## C1. Searching (3 marks)

linear_search checks items one by one, and binary_search repeatedly checks the middle and throws away half the list. Both were tested on the ISBN list. ISBN-1008 is found at index 7, by binary search in 2 steps. ISBN-2000 does not exist, so both return -1, and binary search needs 4 steps to be sure. Binary search needs a sorted list because it decides which half to discard by comparing with the middle item. That only works if everything on the left is smaller and everything on the right is larger.


## C2. Sorting (3 marks)

Hand trace of insertion sort on [7, 3, 9, 1, 5]: start [7, 3, 9, 1, 5]. Pass 1 (insert 3): [3, 7, 9, 1, 5]. Pass 2 (insert 9, already in place): [3, 7, 9, 1, 5]. Pass 3 (insert 1): [1, 3, 7, 9, 5]. Pass 4 (insert 5): [1, 3, 5, 7, 9]. My function prints the same list after every pass.

**Bubble sort** compares neighbouring pairs and swaps them again and again, so the biggest values slowly move to the end. Insertion sort instead takes one item at a time and slides it into the right place in the sorted part on its left.

**Selection sort** finds the smallest item in the unsorted part and puts it at the front, so it makes very few swaps, but it always scans everything. Insertion sort is faster when the list is already nearly sorted.

For the books I used sorted() with key=lambda b: (b["genre"], -b["price"]). The minus sign on the price makes it highest first within each genre while the genre stays A to Z.


## C3. Palindrome titles with two pointers (2 marks)

is_palindrome_title keeps one pointer at the start and one at the end. If a pointer is on a space or punctuation mark it simply moves in, and otherwise it compares the two letters ignoring case, then moves both inwards. No reversed copy of the string is made. Results: Never Odd or Even is True, Monsoon Letters is False, Step on no pets! is True.


## C4. Hashing (5 marks)

genre_frequency counts with a dict (Fiction 4, Programming 3, Data 3). find_duplicates keeps a set of ISBNs already seen and collects any that appear again. two_sum_budget works in one pass: for each book it asks "have I already seen a price equal to budget minus this price?" by looking it up in a dict, so no pair of loops is needed. Budget 900 gives Python Crash Path + The Silent River, budget 1000 gives The Silent River + Algorithms Made Easy, and budget 100 gives None. group_by_author collects titles under each author with a dict of lists.


## C5. Stack and queue (4 marks)

UndoStack uses a Python list where push appends and pop removes from the end, so the last action is undone first. Waitlist uses collections.deque where join appends and next_member removes from the front, so the first member in line is served first. Both raise a clear IndexError message when empty. A plain list is a poor queue because removing from the front with pop(0) makes Python shift every other item one place left, which costs O(n) each time. deque.popleft() is O(1).


## C6. Linked list (3 marks)

Each Node holds a value and a link to the next node. LoanHistory keeps only the head. append walks from the head to the last node and attaches the new one, to_list walks the chain collecting values, and count walks it counting nodes. Without a tail pointer, append has to walk the whole chain first, so it costs O(n). If the list also stored a tail pointer, append would be O(1).


## C7. Recursion (3 marks)

**sum_of_digits:** base case is n < 10, where the answer is n itself; the recursive case is n % 10 plus sum_of_digits(n // 10). sum_of_digits(2026) = 10.

**count_books:** base case is a value that is a plain number, which is added to the total; the recursive case is a value that is itself a dict (a sub-shelf), which is counted by calling count_books on it. count_books(shelf) = 38.

**fib:** base case is n <= 1, which returns n; the recursive case is fib(n-1) + fib(n-2).

Naive fib(35) is slow because it recomputes the same values over and over. The call tree doubles at each level and fib(35) makes almost 30 million calls. The fix is memoization: remember each answer once it is worked out. I added fib_fast with functools.lru_cache, which needs only about 35 calculations.

```
== C1 searching ==
  ISBN-1008: linear -> 7, binary -> (7, 2)  (index, steps)
  ISBN-2000: linear -> -1, binary -> (-1, 4)  (index, steps)

== C2 sorting ==
  start: [7, 3, 9, 1, 5]
  after pass 1: [3, 7, 9, 1, 5]
  after pass 2: [3, 7, 9, 1, 5]
  after pass 3: [1, 3, 7, 9, 5]
  after pass 4: [1, 3, 5, 7, 9]
  result: [1, 3, 5, 7, 9]
  Data         Rs.600  Python for Data
  Data         Rs.520  Cloud Basics
  Data         Rs.420  Data Stories
  Fiction      Rs.380  Never Odd or Even
  Fiction      Rs.350  The Silent River
  Fiction      Rs.310  Hill Station Tales
  Fiction      Rs.299  Monsoon Letters
  Programming  Rs.650  Algorithms Made Easy
  Programming  Rs.550  Python Crash Path
  Programming  Rs.480  Learning SQL Fast

== C3 palindrome titles ==
  'Never Odd or Even': True
  'Monsoon Letters': False
  'Step on no pets!': True

== C4 hashing ==
  genre_frequency: {'Programming': 3, 'Data': 3, 'Fiction': 4}
  find_duplicates: ['ISBN-1001', 'ISBN-1002']
  two_sum_budget(900): ('Python Crash Path', 'The Silent River')
  two_sum_budget(1000): ('The Silent River', 'Algorithms Made Easy')
  two_sum_budget(100): None
  R. Menon: ['Python Crash Path', 'Learning SQL Fast']
  A. Iyer: ['Data Stories', 'Cloud Basics']
  K. Das: ['The Silent River', 'Hill Station Tales']
  S. Rao: ['Monsoon Letters']
  P. Nair: ['Algorithms Made Easy']
  T. Bose: ['Never Odd or Even']
  M. Khan: ['Python for Data']

== C5 stack and queue ==
  peek: delete member M106 | pop: delete member M106 | pop: add book ISBN-1011
  empty stack -> nothing to undo: the stack is empty
  waiting: 3 | next: Anitha R | left: 2
  empty waitlist -> nobody is waiting: the waitlist is empty

== C6 linked list ==
  to_list: ['Python Crash Path', 'The Silent River', 'Python for Data'] | count: 3

== C7 recursion ==
  sum_of_digits(2026) = 10
  count_books(shelf)  = 38
  fib(10) = 55 | fib_fast(35) = 9227465
```


## C8. Big-O table (2 marks)

| Function | Time | Space | Reason |
|---|---|---|---|
| linear_search | O(n) | O(1) | May check every item once; stores nothing extra. |
| binary_search | O(log n) | O(1) | Halves the range each step; only a few variables. |
| insertion_sort | O(n^2) | O(n) | Worst case shifts every item; sorts a copy (best case time is O(n)). |
| sorted() with key | O(n log n) | O(n) | Built-in merge-style sort; builds a new list. |
| is_palindrome_title | O(n) | O(1) | Each character visited once by the two pointers. |
| genre_frequency | O(n) | O(g) | One pass; the dict holds one entry per genre g. |
| find_duplicates | O(n) | O(n) | One pass; set lookups are O(1) on average. |
| two_sum_budget | O(n) | O(n) | One pass with dict lookups; dict can hold n prices. |
| group_by_author | O(n) | O(n) | One pass; every title is stored once. |
| UndoStack methods | O(1) | O(1) | Work only at the end of a list. |
| Waitlist methods | O(1) | O(1) | deque works at both ends in constant time. |
| LoanHistory.append | O(n) | O(1) | Walks to the last node first (no tail pointer). |
| LoanHistory.to_list | O(n) | O(n) | Visits every node and builds a list of them. |
| LoanHistory.count | O(n) | O(1) | Visits every node, keeps one counter. |
| sum_of_digits | O(d) | O(d) | One call per digit d; each call waits on the stack. |
| count_books | O(N) | O(depth) | Visits every entry N once; stack as deep as the nesting. |
| fib (naive) | O(2^n) | O(n) | Call tree doubles; stack depth is n. |
| fib_fast (memo) | O(n) | O(n) | Each value computed once and cached. |

n = number of items, d = number of digits, g = number of genres, N = total entries in the nested shelf.


# Part D: Connecting Python to the Database - 10 marks


## D1. Connection and setup (2 marks)

get_connection() opens booknest.db and turns on foreign keys, and setup(conn) reads schema.sql and runs it, so the whole database is rebuilt from the file every time. The connection is the open line to the database file. It starts and ends transactions (commit and rollback). The cursor is the object that sends one SQL statement and holds the rows that come back, so you can fetch them. conn.execute() quietly creates a cursor for you.


## D2. Parameterized query (2 marks)

member_loans(conn, member_id) joins loans to books and uses a ? placeholder for the member id. The values are passed separately, so they are never mixed into the SQL text. For M101 it prints four loans.


## D3. The danger of string-formatted SQL (2 marks)

unsafe_lookup builds the SQL with an f-string, and safe_lookup uses a placeholder. I called both with x' OR '1'='1. In the unsafe version the quote closes the text early and OR '1'='1' is always true, so it returns all 6 members. The safe version treats the whole string as one email value, finds no such email and returns 0 rows. In a real system the unsafe version would let an attacker read or even delete data.


## D4. return_book with commit and rollback (3 marks)

return_book looks up the loan together with the member type, works out the days late (never below 0) and the fine for that member type, then updates the loan and the book inside one transaction. It commits on success and rolls back on any error. L02 gives Rs.55 (a student, 11 days late) and L05 gives Rs.12 (staff, 6 days late at Rs.2). Returning L02 a second time is rejected because it is already returned, and L99 is rejected because it does not exist. Both rejections roll back, and the copies on the shelf stay at B03 = 2 and B04 = 2, which proves nothing was changed by the failed attempts.

```
Foreign keys on: True

== D2 loans of M101 ==
  ('L01', 'Python Crash Path', '2026-11-01', '2026-11-15', '2026-11-14', 0)
  ('L02', 'The Silent River', '2026-11-20', '2026-12-04', None, 0)
  ('L03', 'Algorithms Made Easy', '2026-12-01', '2026-12-15', None, 0)
  ('L12', 'Python for Data', '2026-12-08', '2026-12-22', None, 0)

== D3 SQL injection test ==
  unsafe rows: 6
  safe rows:   0

== D4 returns on 2026-12-15 ==
  L02: returned, fine Rs.55
  L05: returned, fine Rs.12
  L02: REJECTED and rolled back -> loan L02 was already returned on 2026-12-15
  L99: REJECTED and rolled back -> loan L99 does not exist
  copies on shelf now: B03 = 2 | B04 = 2
```


## D5. SQLAlchemy ORM compared with raw sqlite3 (1 mark)

With SQLAlchemy ORM, each table becomes a Python class and each row an object, so I would write session.add(loan) instead of SQL strings, and the same code could move to another database like PostgreSQL. Raw sqlite3 keeps me close to the SQL and has no extra library. I would choose raw sqlite3 for small scripts, learning and full control over the SQL, and the ORM for bigger applications with many related tables or when the database might change later.


# Part E: Submission and Viva

Before the viva I will run booknest.py, dsa_tools.py and db_layer.py from a fresh virtual environment and run three SQL queries. I can explain the Book class, the binary_search function and the two UPDATE lines of the return transaction line by line.

**GitHub repository link:** (paste your link here)
