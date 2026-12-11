from abc import ABC, abstractmethod
from functools import wraps

class LibraryError(Exception):
    pass
    """Parent of every error raised by BookNest."""

class BookUnavailableError(LibraryError):
    pass
    """No copy of the book is on the shelf right now."""

class BorrowLimitError(LibraryError):
    pass
    """Member already holds the maximum number of books."""

class MemberNotFoundError(LibraryError):
    pass
    """No member with this id exists."""

def log_action(func):
    pass
    """Print a [LOG] line before the wrapped function runs."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] {func.__name__} called")
        return func(*args, **kwargs)
    return wrapper

class Book:
    total_books = 0          

    def __init__(self, isbn, title, author, genre, price, copies=1):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.genre = genre
        self.price = price
        self._copies = copies        
        self._available = copies     
        Book.total_books += 1

    @property
    def available(self):
        return self._available

    @available.setter
    def available(self, value):
        if value < 0 or value > self._copies:
            raise ValueError(
                f"available must be between 0 and {self._copies}, not {value}")
        self._available = value

    def describe(self):
        return (f"{self.title} by {self.author} [{self.genre}] "
                f"Rs.{self.price} - {self.available}/{self._copies} on shelf")

class Member(ABC):
    def __init__(self, member_id, name, email):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.__loans = []       

    @property
    def loans(self):
        return list(self.__loans)    

    @property
    @abstractmethod
    def borrow_limit(self):
        pass
        """How many books this kind of member may hold."""

    @abstractmethod
    def fine_per_day(self):
        pass
        """Rupees charged for each late day."""

    def borrow(self, book):
        if len(self.__loans) >= self.borrow_limit:
            raise BorrowLimitError(
                f"{self.name} already has {self.borrow_limit} books")
        if book.available == 0:
            raise BookUnavailableError(f"'{book.title}' has no copy on the shelf")
        book.available -= 1
        self.__loans.append(book)

    def return_book(self, book, days_late=0):
        if book not in self.__loans:
            raise LibraryError(f"{self.name} has not borrowed '{book.title}'")
        self.__loans.remove(book)
        book.available += 1
        return days_late * self.fine_per_day()

    def describe(self):
        return (f"{self.member_id} {self.name} ({type(self).__name__}) - "
                f"{len(self.__loans)}/{self.borrow_limit} books")


class StudentMember(Member):
    @property
    def borrow_limit(self):
        return 3

    def fine_per_day(self):
        return 5

class StaffMember(Member):
    @property
    def borrow_limit(self):
        return 5

    def fine_per_day(self):
        return 2

    def describe(self):
        return super().describe() + " | staff: higher limit, lower fine"

class Library:
    def __init__(self):
        self.books = {}              
        self.members = {}            
        self.total_fines = 0

    def add_books(self, *books):
        for book in books:
            self.books[book.isbn] = book

    def add_member(self, member, **details):
        for key, value in details.items():      
            setattr(member, key, value)
        self.members[member.member_id] = member

    def _find_member(self, member_id):
        if member_id not in self.members:
            raise MemberNotFoundError(f"no member with id {member_id}")
        return self.members[member_id]

    def _find_book(self, isbn):
        if isbn not in self.books:
            raise LibraryError(f"no book with isbn {isbn}")
        return self.books[isbn]

    @log_action
    def borrow(self, member_id, isbn):
        member = self._find_member(member_id)
        member.borrow(self._find_book(isbn))

    @log_action
    def give_back(self, member_id, isbn, days_late=0):
        member = self._find_member(member_id)
        fine = member.return_book(self._find_book(isbn), days_late)
        self.total_fines += fine
        return fine

    def genre_titles(self):
        genres = sorted({b.genre for b in self.books.values()})
        return {g: [b.title for b in self.books.values() if b.genre == g]
                for g in genres}

    def books_on_loan(self):
        for member in self.members.values():
            for book in member.loans:
                yield member.name, book.title

def print_report(items):
    """Works for anything that has a describe() method."""
    for item in items:
        print(" ", item.describe())

def main():
    library = Library()

    catalogue = [
        ("ISBN-1001", "Python Crash Path", "R. Menon", "Programming", 550, 2),
        ("ISBN-1002", "Data Stories", "A. Iyer", "Data", 420, 1),
        ("ISBN-1003", "The Silent River", "K. Das", "Fiction", 350, 3),
        ("ISBN-1004", "Learning SQL Fast", "R. Menon", "Programming", 480, 2),
        ("ISBN-1005", "Monsoon Letters", "S. Rao", "Fiction", 299, 1),
    ]
    library.add_books(*[Book(*row) for row in catalogue])
    library.add_member(StudentMember("M101", "Anitha R", "anitha@example.com"),
                       city="Chennai")
    library.add_member(StaffMember("M102", "Bharath K", "bharath@example.com"),
                       city="Madurai")

    print("== Validated setter ==")
    empty_shelf = Book("ISBN-0000", "Empty Shelf", "Nobody", "Misc", 100, copies=0)
    try:
        empty_shelf.available = 2
    except ValueError as err:
        print("  Caught:", err)

    actions = [
        ("borrow", "M101", "ISBN-1001"), ("borrow", "M101", "ISBN-1005"),
        ("borrow", "M102", "ISBN-1005"), ("borrow", "M101", "ISBN-1003"),
        ("borrow", "M101", "ISBN-1004"), ("borrow", "M999", "ISBN-1002"),
        ("return", "M101", "ISBN-1005", 4), ("borrow", "M102", "ISBN-1005"),
        ("return", "M102", "ISBN-1005", 3),
    ]

    print("\n== Processing actions ==")
    failed = 0
    for kind, member_id, isbn, *extra in actions:
        print(f"-> {kind} {member_id} {isbn}")
        try:
            if kind == "borrow":
                library.borrow(member_id, isbn)
                print("   done")
            else:
                fine = library.give_back(member_id, isbn, *extra)
                print(f"   returned, fine Rs.{fine}")
        except LibraryError as err:
            failed += 1
            print(f"   FAILED: {err}")
        finally:
            print("   (action finished)")
    print(f"\nFailed actions: {failed}")

    print("\n== Reports (same function, two kinds of object) ==")
    print("Books:")
    print_report(library.books.values())
    print("Members:")
    print_report(library.members.values())

    print("\n== Books on loan ==")
    for name, title in library.books_on_loan():
        print(f"  {name}: {title}")

    print("\n== Titles by genre ==")
    for genre, titles in library.genre_titles().items():
        print(f"  {genre}: {titles}")

    cheap = list(filter(lambda b: b.price < 400, library.books.values()))
    print("\n== Books under Rs.400 ==")
    print("  ", [b.title for b in cheap])

    with_gst = list(map(lambda b: (b.title, round(b.price * 1.10, 2)),
                        library.books.values()))
    print("\n== Prices with 10% GST ==")
    for title, price in with_gst:
        print(f"  {title}: Rs.{price}")

    print(f"\nTotal fines collected: Rs.{library.total_fines}")
    print(f"Total Book objects created: {Book.total_books}")

if __name__ == "__main__":
    main()