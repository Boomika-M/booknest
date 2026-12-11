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

