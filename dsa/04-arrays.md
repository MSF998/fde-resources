# Arrays

Source: 10 lessons (Arrays intro, static vs dynamic, implementing an array, strings and arrays, reverse a string, merge sorted arrays, review). Lessons 003, 011 had no transcript. The course codes in JavaScript, so the code here does too. Code, traces and the in-place variants are added beyond the lessons and marked.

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

```js
class MyArray {
  constructor() {
    this.length = 0;
    this.data = {};
  }

  get(index) {
    return this.data[index];                 // O(1)
  }

  push(item) {
    this.data[this.length] = item;           // O(1)
    this.length++;
    return this.length;
  }

  pop() {
    const last = this.data[this.length - 1]; // O(1)
    delete this.data[this.length - 1];
    this.length--;
    return last;
  }

  delete(index) {
    const item = this.data[index];
    for (let i = index; i < this.length - 1; i++) {
      this.data[i] = this.data[i + 1];       // shift left: this loop is the O(n)
    }
    delete this.data[this.length - 1];       // drop the stale last slot
    this.length--;
    return item;
  }
}
```

Example: `delete(1)` on `['a','b','c','d']` shifts `c` and `d` left, drops the stale last slot and leaves `['a','c','d']`. Test deleting the first item (most shifting), the last (none) and the only item.

**Strings are arrays of characters**

- Treat string questions as array questions: convert to an array of characters (or index with `s[i]`), loop or use a built-in, then join back to a string.

**Exercise 1: reverse a string**

- Check input first: not a string, missing, or length < 2 means nothing to do (return it).
- Version 1: loop `i` from `length-1` down to 0, append `s[i]` to a new array, then join it. O(n) time, O(n) space.
- Version 2: split into characters, reverse with the built-in, join.
- Interview point: many solutions are fine; explain trade-offs. Built-ins are shorter but know what they cost (O(n)).

*Code added beyond the course lessons.*

```js
// Version 1: loop backwards into a new array
function reverse(str) {
  if (typeof str !== "string" || str.length < 2) return str;
  const backwards = [];
  for (let i = str.length - 1; i >= 0; i--) {
    backwards.push(str[i]);
  }
  return backwards.join("");
}
```

- JavaScript strings cannot be changed in place, so any string version needs O(n) extra space.
- If the question gives you an array of characters and says "in place" or "O(1) extra space" (LeetCode 344), swap from both ends (`left` and `right` move inwards). This is the [two pointers](./patterns/two-pointers.md) pattern.
- Edge cases to say out loud: empty string, one character, an even length and an odd length (the middle item stays put), spaces and repeated letters.

**Exercise 2: merge two sorted arrays** (e.g. `[0,3,4,31]` + `[4,6,30]` gives `[0,3,4,4,6,30,31]`)

- Edge cases first: if one array is empty, return the other.
- Two-pointer idea: keep the current item and index of each array. While either has items, compare the two current items, append the smaller to `merged`, advance that array's pointer.
- Gotcha: one array runs out before the other, so check for that before comparing. Take from the first array if the second is used up, or if the first still has an item and it is smaller; otherwise take from the second.
- Complexity: O(a + b) time, O(a + b) space for the new array. (Not stated in the lesson. Sorting the concatenation would be O(n log n) and ignores the sorted input.)
- Interview points: test as you go, print values, and say out loud that you would extract `should_take_first_item`-style helper functions for readability even if you don't have time to code it.

*Code added beyond the course lessons.*

```js
function mergeSortedArrays(a, b) {
  if (a.length === 0) return b;
  if (b.length === 0) return a;

  const merged = [];
  let i = 0;
  let j = 0;
  while (i < a.length || j < b.length) {
    const takeFirst = j >= b.length || (i < a.length && a[i] <= b[j]);
    if (takeFirst) {
      merged.push(a[i++]);
    } else {
      merged.push(b[j++]);
    }
  }
  return merged;
}
```

- Taking `a` on a tie keeps equal items in their original order. Test: both empty, one empty, different lengths.
- Follow-up: merging into an array that already has room (LeetCode 88) fills from the back, see [two pointers](./patterns/two-pointers.md#variants).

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
| Reverse a string? | Convert to array, reverse (loop or built-in), join; O(n). In place on a character array: two pointers, O(1) space |
| Merge two sorted arrays? | Two pointers, take the smaller each step; O(a+b) time and space |
| Why handle empty arrays first? | Returns early and avoids comparing missing items |
| When is an array a poor choice? | Frequent inserts or deletes at the front or middle |

**Next:** [array patterns](./patterns/README.md) (identifying the pattern, two pointers, sliding window, prefix sums, binary search).

---

[Previous](./03-data-structures.md) · [Index](./README.md) · [Next](./05-hash-tables.md)
