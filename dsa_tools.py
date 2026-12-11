from collections import deque
from functools import lru_cache

BOOKS = [
    {"isbn": "ISBN-1001", "title": "Python Crash Path",    "author": "R. Menon", "genre": "Programming", "price": 550},
    {"isbn": "ISBN-1002", "title": "Data Stories",         "author": "A. Iyer",  "genre": "Data",        "price": 420},
    {"isbn": "ISBN-1003", "title": "The Silent River",     "author": "K. Das",   "genre": "Fiction",     "price": 350},
    {"isbn": "ISBN-1004", "title": "Learning SQL Fast",    "author": "R. Menon", "genre": "Programming", "price": 480},
    {"isbn": "ISBN-1005", "title": "Monsoon Letters",      "author": "S. Rao",   "genre": "Fiction",     "price": 299},
    {"isbn": "ISBN-1006", "title": "Algorithms Made Easy", "author": "P. Nair",  "genre": "Programming", "price": 650},
    {"isbn": "ISBN-1007", "title": "Never Odd or Even",    "author": "T. Bose",  "genre": "Fiction",     "price": 380},
    {"isbn": "ISBN-1008", "title": "Cloud Basics",         "author": "A. Iyer",  "genre": "Data",        "price": 520},
    {"isbn": "ISBN-1009", "title": "Python for Data",      "author": "M. Khan",  "genre": "Data",        "price": 600},
    {"isbn": "ISBN-1010", "title": "Hill Station Tales",   "author": "K. Das",   "genre": "Fiction",     "price": 310},
]

# C1 searching
# Time O(n), space O(1)
def linear_search(items, target):
    for index, value in enumerate(items):
        if value == target:
            return index
    return -1

# Time O(log n), space O(1)
def binary_search(sorted_items, target):
    low, high = 0, len(sorted_items) - 1
    steps = 0
    while low <= high:
        steps += 1
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid, steps
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, steps

# C2 sorting
# Time O(n^2) worst, O(n) best; space O(n) because we sort a copy
def insertion_sort(values, show=False):
    items = list(values)
    for i in range(1, len(items)):
        current = items[i]
        j = i - 1
        while j >= 0 and items[j] > current:
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = current
        if show:
            print(f"  after pass {i}: {items}")
    return items

# Time O(n log n), space O(n)
def sort_by_genre_then_price(books):
    return sorted(books, key=lambda b: (b["genre"], -b["price"]))

#C3 two pointers 
# Time O(n), space O(1)
def is_palindrome_title(title):
    left, right = 0, len(title) - 1
    while left < right:
        if not title[left].isalnum():
            left += 1
        elif not title[right].isalnum():
            right -= 1
        elif title[left].lower() != title[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True

# C4 hashing
# Time O(n), space O(g) where g = number of genres
def genre_frequency(books):
    counts = {}
    for book in books:
        counts[book["genre"]] = counts.get(book["genre"], 0) + 1
    return counts

# Time O(n), space O(n)
def find_duplicates(isbns):
    seen, repeated = set(), set()
    for isbn in isbns:
        if isbn in seen:
            repeated.add(isbn)
        seen.add(isbn)
    return sorted(repeated)

# Time O(n), space O(n): one pass, remember price -> title
def two_sum_budget(books, budget):
    seen = {}
    for book in books:
        missing = budget - book["price"]
        if missing in seen:
            return seen[missing], book["title"]
        seen[book["price"]] = book["title"]
    return None

# Time O(n), space O(n)
def group_by_author(books):
    groups = {}
    for book in books:
        groups.setdefault(book["author"], []).append(book["title"])
    return groups

# C5 stack and queue 
class UndoStack:
    """Last action in is the first one undone. Every method is O(1)."""

    def __init__(self):
        self._actions = []

    def push(self, action):
        self._actions.append(action)

    def pop(self):
        if self.is_empty():
            raise IndexError("nothing to undo: the stack is empty")
        return self._actions.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("nothing to peek at: the stack is empty")
        return self._actions[-1]

    def is_empty(self):
        return not self._actions

class Waitlist:
    """First member in is the first served. Every method is O(1)."""

    def __init__(self):
        self._queue = deque()

    def join(self, member):
        self._queue.append(member)

    def next_member(self):
        if not self._queue:
            raise IndexError("nobody is waiting: the waitlist is empty")
        return self._queue.popleft()

    def length(self):
        return len(self._queue)