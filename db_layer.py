import sqlite3
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_FILE = str(HERE / "booknest.db")
SCHEMA_FILE = HERE / "schema.sql"
SCHEMA_FALLBACK = HERE / "schema_local.txt"   # same text, for PCs that block .sql files
FINE_PER_DAY = {"Student": 5, "Staff": 2}     

def get_connection(db_file=DB_FILE):
    conn = sqlite3.connect(db_file)
    conn.execute("PRAGMA foreign_keys = ON")    
    return conn

def setup(conn):
    """Build every table and the starting data from schema.sql."""
    try:
        script = SCHEMA_FILE.read_text(encoding="utf-8")
    except PermissionError:           # some locked-down PCs refuse .sql files
        script = SCHEMA_FALLBACK.read_text(encoding="utf-8")
    conn.executescript(script)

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



def return_book(conn, loan_id, return_date):
    """Return a loan: update loan + book together, or change nothing."""
    try:
        row = conn.execute(
            """SELECT l.book_id, l.due_date, l.return_date, m.member_type
               FROM loans l JOIN members m ON m.member_id = l.member_id
               WHERE l.loan_id = ?""", (loan_id,)).fetchone()
        if row is None:
            raise ValueError(f"loan {loan_id} does not exist")
        book_id, due_date, already_returned, member_type = row
        if already_returned is not None:
            raise ValueError(f"loan {loan_id} was already returned on {already_returned}")

        days_late = max(0, (date.fromisoformat(return_date)
                            - date.fromisoformat(due_date)).days)
        fine = days_late * FINE_PER_DAY[member_type]

        conn.execute("UPDATE loans SET return_date = ?, fine = ? WHERE loan_id = ?",
                     (return_date, fine, loan_id))
        conn.execute("UPDATE books SET available = available + 1 WHERE book_id = ?",
                     (book_id,))
        conn.commit()
        return fine
    except Exception:
        conn.rollback()
        raise


def shelf_count(conn, book_id):
    return conn.execute("SELECT available FROM books WHERE book_id = ?",
                        (book_id,)).fetchone()[0]

def main():
    conn = get_connection()
    setup(conn)
    print("Foreign keys on:", conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1)

    print("\n== D2 loans of M101 ==")
    for row in member_loans(conn, "M101"):
        print(" ", row)

    print("\n== D3 SQL injection test ==")
    trick = "x' OR '1'='1"
    print("  unsafe rows:", len(unsafe_lookup(conn, trick)))
    print("  safe rows:  ", len(safe_lookup(conn, trick)))

    print("\n== D4 returns on 2026-12-15 ==")
    for loan_id in ("L02", "L05", "L02", "L99"):
        try:
            fine = return_book(conn, loan_id, "2026-12-15")
            print(f"  {loan_id}: returned, fine Rs.{fine}")
        except ValueError as err:
            print(f"  {loan_id}: REJECTED and rolled back -> {err}")
    print("  copies on shelf now: B03 =", shelf_count(conn, "B03"),
          "| B04 =", shelf_count(conn, "B04"))
    conn.close()

if __name__ == "__main__":
    main()