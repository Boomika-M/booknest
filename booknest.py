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

