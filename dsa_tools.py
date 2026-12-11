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

# C6 linked list
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LoanHistory:
    def __init__(self):
        self.head = None

    # Time O(n), space O(1)
    def append(self, data):
        node = Node(data)
        if self.head is None:
            self.head = node
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = node

    # Time O(n), space O(n) for the list we build
    def to_list(self):
        result, current = [], self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    # Time O(n), space O(1)
    def count(self):
        total, current = 0, self.head
        while current:
            total += 1
            current = current.next
        return total

# C7 recursion 
# Time O(d) for d digits, space O(d) call stack
def sum_of_digits(n):
    n = abs(n)
    if n < 10:                                 
        return n
    return n % 10 + sum_of_digits(n // 10)       
# Time O(N) for N entries, space O(depth)
def count_books(shelf):
    total = 0
    for value in shelf.values():
        if isinstance(value, dict):
            total += count_books(value)          
        else:
            total += value                       
    return total

# Time O(2^n), space O(n)
def fib(n):
    if n <= 1:                                   
        return n
    return fib(n - 1) + fib(n - 2)               

# Time O(n), space O(n)
@lru_cache(maxsize=None)
def fib_fast(n):
    if n <= 1:
        return n
    return fib_fast(n - 1) + fib_fast(n - 2)

SHELF = {"Fiction": {"Novels": 12, "Short stories": 5},
         "Tech": {"Python": 8, "Data": {"SQL": 4, "Cloud": 3}},
         "Magazines": 6}

if __name__ == "__main__":
    isbns = [b["isbn"] for b in BOOKS]

    print("== C1 searching ==")
    for target in ("ISBN-1008", "ISBN-2000"):
        print(f"  {target}: linear -> {linear_search(isbns, target)}, "
              f"binary -> {binary_search(isbns, target)}  (index, steps)")

    print("\n== C2 sorting ==")
    print("  start:", [7, 3, 9, 1, 5])
    print("  result:", insertion_sort([7, 3, 9, 1, 5], show=True))
    for b in sort_by_genre_then_price(BOOKS):
        print(f"  {b['genre']:<12} Rs.{b['price']}  {b['title']}")

    print("\n== C3 palindrome titles ==")
    for t in ("Never Odd or Even", "Monsoon Letters", "Step on no pets!"):
        print(f"  {t!r}: {is_palindrome_title(t)}")

    print("\n== C4 hashing ==")
    print("  genre_frequency:", genre_frequency(BOOKS))
    print("  find_duplicates:", find_duplicates(
        ["ISBN-1001", "ISBN-1002", "ISBN-1001", "ISBN-1005", "ISBN-1002", "ISBN-1009"]))
    for budget in (900, 1000, 100):
        print(f"  two_sum_budget({budget}):", two_sum_budget(BOOKS, budget))
    for author, titles in group_by_author(BOOKS).items():
        print(f"  {author}: {titles}")

    print("\n== C5 stack and queue ==")
    undo = UndoStack()
    undo.push("add book ISBN-1011")
    undo.push("delete member M106")
    print("  peek:", undo.peek(), "| pop:", undo.pop(), "| pop:", undo.pop())
    try:
        undo.pop()
    except IndexError as err:
        print("  empty stack ->", err)
    line = Waitlist()
    for who in ("Anitha R", "Celina D", "Faizal A"):
        line.join(who)
    print("  waiting:", line.length(), "| next:", line.next_member(),
          "| left:", line.length())
    line.next_member()
    line.next_member()
    try:
        line.next_member()
    except IndexError as err:
        print("  empty waitlist ->", err)

    print("\n== C6 linked list ==")
    history = LoanHistory()
    for title in ("Python Crash Path", "The Silent River", "Python for Data"):
        history.append(title)
    print("  to_list:", history.to_list(), "| count:", history.count())

    print("\n== C7 recursion ==")
    print("  sum_of_digits(2026) =", sum_of_digits(2026))
    print("  count_books(shelf)  =", count_books(SHELF))
    print("  fib(10) =", fib(10), "| fib_fast(35) =", fib_fast(35))