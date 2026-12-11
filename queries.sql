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