import sqlite3
from datetime import date

DB_FILE = "booknest.db"
SCHEMA_FILE = "schema.sql"
FINE_PER_DAY = {"Student": 5, "Staff": 2}     

def get_connection(db_file=DB_FILE):
    conn = sqlite3.connect(db_file)
    conn.execute("PRAGMA foreign_keys = ON")    
    return conn

def setup(conn):
    """Build every table and the starting data from schema.sql."""
    with open(SCHEMA_FILE, encoding="utf-8") as f:
        conn.executescript(f.read())

def member_loans(conn, member_id):
    sql = """
        SELECT l.loan_id, b.title, l.loan_date, l.due_date, l.return_date, l.fine
        FROM loans l
        JOIN books b ON b.book_id = l.book_id
        WHERE l.member_id = ?
        ORDER BY l.loan_date
    """
    return conn.execute(sql, (member_id,)).fetchall()

def unsafe_lookup(conn, email):
    sql = f"SELECT member_id, name, email FROM members WHERE email = '{email}'"
    return conn.execute(sql).fetchall()

def safe_lookup(conn, email):
    sql = "SELECT member_id, name, email FROM members WHERE email = ?"
    return conn.execute(sql, (email,)).fetchall()