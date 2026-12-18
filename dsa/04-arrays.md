# Arrays

Source: 10 lessons (Arrays intro, static vs dynamic, implementing an array, strings and arrays, review). Lessons 003, 011 had no transcript. The course codes in JavaScript; the code here is Python. Code added beyond the lessons is marked.

**What an array is**

- Items stored one after another (contiguous memory), accessed by index starting at 0. Smallest memory footprint of any data structure, fewest rules.
- Best when you just store and iterate, or know the index you need.
- Example sizing: 4 items x 4 bytes (32-bit) = 16 bytes. (The lesson says "20 or 16"; 16 is right.)

**Big O of array operations**

| Operation | Time | Why |
| --- | --- | --- |
| Access by index | O(1) | Computer knows the start address and index |
| Append | O(1)\* | Writes at the end, no looping |
| Remove last | O(1) | Last position is known |
| Add at start | O(n) | Every index must shift by one |
| Insert in middle | O(n) | About n/2 shifts, constants dropped |
| Delete | O(n) | Items after it shift left |
| Search (unsorted) | O(n) | Check each item |

\*Dynamic arrays: see below.

**Static vs dynamic arrays**

- Static (C++ `int a[20]`): fixed size declared up front, because adjacent memory after it is not guaranteed free. Adding past the limit means copying to a bigger block by hand.
- Dynamic (Python lists, Java ArrayList, JavaScript arrays): copy to a new, larger block automatically when full. Easier, but you give up control over memory (low-level languages like C++ can be faster because of that control).
- Why append is "O(1) mostly, sometimes O(n)": when the block is full, the array is copied into a new block (the course shows 4 to 8 slots, 7 to 14). That copy is O(n). Most appends are cheap, so the average (amortized) cost stays O(1).
- In interviews assume dynamic arrays and O(1) append; mention the occasional O(n) resize if asked.

**Implementing an array (rarely asked, but it shows why the Big O is what it is)**

- A class holding `length` and a `data` object from integer index to item is enough.
- `get(i)` returns `data[i]`. `push(item)` sets `data[length] = item` then adds 1 to `length`. `pop()` reads `data[length-1]`, deletes it, then subtracts 1 from `length`.
- `delete(index)`: save the item, shift everything after it left by one in a loop (`data[i] = data[i+1]`), then delete the last slot and subtract 1 from `length`. The loop is exactly why delete is O(n). Forgetting to delete the last slot leaves a stale duplicate.
- Lesson point: data structures are things you can build yourself, often on top of other structures.

*Code added beyond the course lessons.*

```python
class MyArray:
    def __init__(self):
        self.length = 0
        self.data = {}

    def get(self, index):
        return self.data[index]                  # O(1)

    def push(self, item):
        self.data[self.length] = item            # O(1)
        self.length += 1
        return self.length

    def pop(self):
        last = self.data[self.length - 1]        # O(1)
        del self.data[self.length - 1]
        self.length -= 1
        return last

    def delete(self, index):
        item = self.data[index]
        for i in range(index, self.length - 1):
            self.data[i] = self.data[i + 1]      # shift left: this loop is the O(n)
        del self.data[self.length - 1]           # drop the stale last slot
        self.length -= 1
        return item
```

Example: `delete(1)` on `['a','b','c','d']` shifts `c` and `d` left, drops the stale last slot and leaves `['a','c','d']`. Test deleting the first item (most shifting), the last (none) and the only item.

**Strings are arrays of characters**

- Treat string questions as array questions: convert to an array of characters (or index with `s[i]`), loop or use a built-in, then join back to a string.

**Arrays review: when to use**

- Good: fast lookups by index, fast adds and removes at the end, ordered, cache-friendly (items sit next to each other in memory), good for sorted data.
- Bad: slow inserts and deletes except at the end (shifting), static arrays have a fixed size.
- Arrays reappear later as the base for stacks and queues.

**Interview line:** "Arrays give O(1) index access and O(1) amortized append because items sit contiguously; inserting or deleting anywhere but the end is O(n) because the following items must shift. Dynamic arrays resize by copying into a bigger block, so a single append can be O(n) but the average is O(1). I treat strings as arrays of characters."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why is array access O(1)? | Start address plus index tells the computer exactly where the item is |
| Why is adding at the start O(n)? | Every existing item's index moves up by one |
| Why can append be O(n)? | A full dynamic array is copied into a bigger block; amortized it is O(1) |
| Static vs dynamic array? | Static has a fixed size set up front; dynamic resizes itself by copying |
| When is an array a poor choice? | Frequent inserts or deletes at the front or middle |

**Next:** [array patterns](./patterns/README.md) (identifying the pattern, two pointers, sliding window, prefix sums, binary search).

---

[Previous](./03-data-structures.md) · [Index](./README.md) · [Next](./05-hash-tables.md)
