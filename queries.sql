-- BookNest queries (Part A). Run schema.sql first.
-- "Today" in this project is 2026-12-15.

-- ===== A4 Filtering =====

-- A4(a) Fiction books priced between 300 and 400, most expensive first
SELECT title, price
FROM books
WHERE genre = 'Fiction' AND price BETWEEN 300 AND 400
ORDER BY price DESC;

-- A4(b) Books whose title contains "Python"
SELECT title, author
FROM books
WHERE title LIKE '%Python%';

-- A4(c) Members from Chennai or Madurai who joined during 2025
SELECT member_id, name, city, join_date
FROM members
WHERE city IN ('Chennai', 'Madurai')
  AND join_date BETWEEN '2025-01-01' AND '2025-12-31';


-- ===== A5 Joins =====

-- A5(a) INNER JOIN: books currently on loan, earliest due date first
SELECT m.name, b.title, l.due_date
FROM loans l
INNER JOIN books   b ON b.book_id   = l.book_id
INNER JOIN members m ON m.member_id = l.member_id
WHERE l.return_date IS NULL
ORDER BY l.due_date;

-- A5(b) LEFT JOIN: books that have never been borrowed
SELECT b.book_id, b.title
FROM books b
LEFT JOIN loans l ON l.book_id = b.book_id
WHERE l.loan_id IS NULL;

-- A5(c) RIGHT JOIN: every member with their number of loans (0 included)
-- (RIGHT JOIN needs SQLite 3.39 or newer)
SELECT m.member_id, m.name, COUNT(l.loan_id) AS total_loans
FROM loans l
RIGHT JOIN members m ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
ORDER BY m.member_id;

-- A5(d) FULL OUTER JOIN is explained in answers.md


-- ===== A6 Aggregations =====

-- A6(a) Members with 3 or more loans in total
SELECT m.name, COUNT(*) AS total_loans
FROM loans l
JOIN members m ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(*) >= 3;

-- A6(b) Per genre: number of loans, total fines, highest fine
SELECT b.genre,
       COUNT(*)    AS loans,
       SUM(l.fine) AS total_fines,
       MAX(l.fine) AS highest_fine
FROM loans l
JOIN books b ON b.book_id = l.book_id
GROUP BY b.genre;

-- A6(c) Per genre: average (1 decimal), minimum and maximum book price
SELECT genre,
       ROUND(AVG(price), 1) AS avg_price,
       MIN(price)           AS min_price,
       MAX(price)           AS max_price
FROM books
GROUP BY genre;

-- ===== A7 Subqueries =====

-- A7(a) Books priced above the average book price
SELECT title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price;

-- A7(b) Members who have an overdue loan (not returned, due before 2026-12-15)
SELECT name
FROM members
WHERE member_id IN (SELECT member_id
                    FROM loans
                    WHERE return_date IS NULL AND due_date < '2026-12-15');


-- ===== A8 Transactions =====
-- Anitha returns L02 on 2026-12-15. Due date was 2026-12-04, so 11 days late.
-- Student fine = 11 x Rs.5 = Rs.55.

-- Check L02 and its book (run before and after)
SELECT l.loan_id, l.return_date, l.fine, b.book_id, b.copies, b.available
FROM loans l
JOIN books b ON b.book_id = l.book_id
WHERE l.loan_id = 'L02';

-- Transaction 1: COMMIT
BEGIN TRANSACTION;
UPDATE loans SET return_date = '2026-12-15', fine = 55 WHERE loan_id = 'L02';
UPDATE books SET available = available + 1 WHERE book_id = 'B03';
COMMIT;

-- Check B02 (run before and after the rollback)
SELECT book_id, copies, available FROM books WHERE book_id = 'B02';

-- Transaction 2: ROLLBACK on purpose
BEGIN TRANSACTION;
UPDATE books SET available = available - 1 WHERE book_id = 'B02';
ROLLBACK;


-- ===== A9 Indexes =====

-- Plan BEFORE the index
EXPLAIN QUERY PLAN SELECT * FROM loans WHERE member_id = 'M101';

-- Create an index on the column we search by
CREATE INDEX idx_loans_member ON loans(member_id);

-- Plan AFTER the index
EXPLAIN QUERY PLAN SELECT * FROM loans WHERE member_id = 'M101';