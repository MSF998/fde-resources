# Arrays

Source: 10 lessons (Arrays intro, static vs dynamic, implementing an array, strings and arrays, reverse a string, merge sorted arrays, review). Lessons 003, 011 had no transcript.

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
- Dynamic (Python lists, Java ArrayList): copy to a new, larger block automatically when full. Easier, but you give up control over memory (low-level languages like C++ can be faster because of that control).
- Why append is "O(1) mostly, sometimes O(n)": when the block is full, the array is copied into a new block (the course shows 4 to 8 slots, 7 to 14). That copy is O(n). Most appends are cheap, so the average (amortized) cost stays O(1).
- In interviews assume dynamic arrays and O(1) append; mention the occasional O(n) resize if asked.

**Implementing an array (not usually asked)**

- A class holding `length` and a `data` map from integer index to item is enough.
- `get(i)` returns `data[i]`. `append(item)` sets `data[length] = item` then adds 1 to `length`. `remove_last()` reads `data[length-1]`, deletes it, then subtracts 1 from `length`.
- `delete(index)`: save the item, shift everything after it left by one in a loop (`data[i] = data[i+1]`), then delete the last slot and subtract 1 from `length`. The loop is exactly why delete is O(n). Forgetting to delete the last slot leaves a stale duplicate.
- Lesson point: data structures are things you can build yourself, often on top of other structures.

**Strings are arrays of characters**

- Treat string questions as array questions: convert to an array of characters (or index with `s[i]`), loop or use a built-in, then join back to a string.

**Exercise 1: reverse a string**

- Check input first: not a string, missing, or length < 2 means nothing to do (return it).
- Version 1: loop `i` from `length-1` down to 0, append `s[i]` to a new array, then join it. O(n) time, O(n) space.
- Version 2: split into characters, reverse with the built-in, join.
- Interview point: many solutions are fine; explain trade-offs. Built-ins are shorter but know what they cost (O(n)).

**Exercise 2: merge two sorted arrays** (e.g. `[0,3,4,31]` + `[4,6,30]` gives `[0,3,4,4,6,30,31]`)

- Edge cases first: if one array is empty, return the other.
- Two-pointer idea: keep the current item and index of each array. While either has items, compare the two current items, append the smaller to `merged`, advance that array's pointer.
- Gotcha: one array runs out before the other, so check for that before comparing. Take from the first array if the second is used up, or if the first still has an item and it is smaller; otherwise take from the second.
- Complexity: O(a + b) time, O(a + b) space for the new array. (Not stated in the lesson. Sorting the concatenation would be O(n log n) and ignores the sorted input.)
- Interview points: test as you go, print values, and say out loud that you would extract `should_take_first_item`-style helper functions for readability even if you don't have time to code it.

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
| Reverse a string? | Convert to array, reverse (loop or built-in), join; O(n) |
| Merge two sorted arrays? | Two pointers, take the smaller each step; O(a+b) time and space |
| Why handle empty arrays first? | Returns early and avoids comparing missing items |
| When is an array a poor choice? | Frequent inserts or deletes at the front or middle |

**LeetCode after this topic:** [344. Reverse String](https://leetcode.com/problems/reverse-string/) (Easy; in place with two pointers, O(1) space), [88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) (Easy; merge into `nums1` from the back), and [1. Two Sum](https://leetcode.com/problems/two-sum/) if not done yet.

## Array patterns

A pattern is a reusable shape of solution. Find the clues in the question, then reach for the matching pattern.

### How to identify the pattern

*Added beyond the course lessons.*

**Read the question for four things**

1. **What shape is the answer?** A contiguous stretch, a pair, one position, or a rearranged array.
2. **What do you know about the input?** Sorted or not, negative numbers or not.
3. **What are you allowed to spend?** "In place" or "O(1) extra space" rules out building a new array or hash map.
4. **What work does brute force repeat?** The pattern is whatever removes that repetition.

```mermaid
flowchart TD
    A[Array question] --> B{Contiguous subarray or substring?}
    B -->|Yes| C{What is asked?}
    C -->|Many range sums| P[Prefix sums]
    C -->|Count or find sum equal to k| H[Prefix sums + hash map]
    C -->|Longest, shortest or best| D{Does shrinking the window reliably fix it?}
    D -->|Yes| W[Sliding window]
    D -->|No, e.g. negatives with a sum rule| H
    B -->|No| E{Sorted, or can you sort it?}
    E -->|Find one value or boundary| BS[Binary search]
    E -->|Find a pair or triplet| T[Two pointers]
    E -->|Not sorted| F{Edit in place?}
    F -->|Yes| T
    F -->|No, need to look items up| M[Hash map]
```

The chart is a first guess, not a rule. Check it against a small example before coding. The hash map patterns are in [Hash tables](./05-hash-tables.md#hash-map-patterns).

| Clue words | What brute force repeats | Pattern |
| --- | --- | --- |
| "pair", "sorted", "reverse", "palindrome", "in place", "remove", "move" | Checking every pair, or shifting items again and again | Two pointers |
| "subarray", "substring", "consecutive", "of size k", "longest", "shortest", "at most" | Recomputing each stretch from scratch | Sliding window |
| "sum between index l and r", "many queries", "sum equals k", "pivot" | Adding up the same items again | Prefix sums |
| "sorted", "find", "first or last position", "insert position", "O(log n)" | Checking items that sorting already rules out | Binary search |

**The check that confirms each one**

| Pattern | Use it only if you can say |
| --- | --- |
| Two pointers | "After this comparison, I know which pointer to move and what I can safely skip" |
| Sliding window | "Growing moves the window one way (towards breaking the rule, or towards meeting it) and shrinking moves it back" |
| Prefix sums | "The array does not change between queries, and a range is one total minus another" |
| Binary search | "One look at the middle tells me which half cannot hold the answer" |

**Traps**

- Subarray and substring are contiguous. A **subsequence** can skip items, so a sliding window does not fit.
- Sorting loses the original indexes. If the question wants indexes of an unsorted array (Two Sum), use a hash map.
- Two pointers does not always need sorted input. In [11. Container With Most Water](https://leetcode.com/problems/container-with-most-water/) you move the shorter side, because keeping it can never give a bigger area.
- A large input (around 100,000 items) usually means O(n) or O(n log n) is expected, so nested loops are too slow.

**Practise identifying** (name the pattern before reading the right column)

| Question | Pattern and why |
| --- | --- |
| Largest sum of k consecutive numbers | Sliding window, fixed size |
| Shortest subarray with sum at least k, all positive | Sliding window, variable size |
| Count subarrays that sum to k, negatives allowed | Prefix sums + hash map: shrinking does not reliably lower the sum |
| Remove duplicates from a sorted array in place | Two pointers, read and write |
| Indexes of two numbers that add to a target, unsorted | Hash map: sorting would lose the indexes |
| First and last position of a value in a sorted array | Binary search, run once for each boundary |

**Say it in the interview:** "The input is sorted and I need a pair, so instead of checking every pair I can move two pointers inwards, which takes O(n) time and O(1) space."

### The patterns

**1. Two pointers**

- Idea: keep two indexes and move them by a rule, instead of checking every pair.
- Opposite ends: start at both ends. For a pair with a target sum in a sorted array, move the left pointer up if the sum is too small and the right pointer down if it is too big.
- Example: `[1,3,4,6,8]`, target 10. 1+8=9 (move left), 3+8=11 (move right), 3+6=9 (move left), 4+6=10 (found).
- Same direction: a read pointer visits every item and a write pointer marks where the next kept item goes. Moving zeroes to the end turns `[0,1,0,3,12]` into `[1,3,12,0,0]`.
- Cost: O(n) time, O(1) extra space. Merging two sorted arrays (exercise 2 above) is also this pattern.
- Practice: [344. Reverse String](https://leetcode.com/problems/reverse-string/), [167. Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/), [283. Move Zeroes](https://leetcode.com/problems/move-zeroes/)

**2. Sliding window**

- Idea: keep a stretch of neighbouring items and update it as it moves, instead of recomputing each stretch.
- Fixed size k: add the item entering, subtract the item leaving. For `[2,1,5,1,3,2]` and k=3 the sums are 8, 7, 9, 6, so the best is 9.
- Variable size: move the right end to grow. While the window breaks the rule, move the left end to shrink. Record the best valid window.
- Example: longest substring without repeats in `abcabcbb` is `abc`, length 3.
- Cost: O(n), because each end only moves forward. A sum rule such as "at least k" needs non-negative numbers, otherwise shrinking does not reliably lower the sum.
- Practice: [643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/), [3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

**3. Prefix sums**

- Idea: precompute running totals once, then any range sum is one subtraction.
- `prefix[i]` is the sum of the first `i` items, so the sum from index `l` to `r` is `prefix[r+1] - prefix[l]`.
- Example: `[3,1,4,1,5]` gives prefix `[0,3,4,8,9,14]`. The sum of indexes 1 to 3 is 9 - 3 = 6.
- Cost: O(n) to build, O(1) per query, O(n) space.
- Practice: [303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/), [724. Find Pivot Index](https://leetcode.com/problems/find-pivot-index/)

**4. Binary search**

- Idea: look at the middle of a sorted range and throw away the half that cannot hold the answer.
- Keep `low` and `high`. While `low <= high`, check the middle. If it is too small set `low = mid + 1`, if too big set `high = mid - 1`.
- Example: find 9 in `[1,3,5,7,9,11]`. The middle is 5 (go right), then 9 (found).
- Cost: O(log n) time, O(1) space.
- Practice: [704. Binary Search](https://leetcode.com/problems/binary-search/), [35. Search Insert Position](https://leetcode.com/problems/search-insert-position/)

---

[Previous](./03-data-structures.md) · [Index](./README.md) · [Next](./05-hash-tables.md)
