# Array patterns

A pattern is a reusable shape of solution. Find the clues in the question, then reach for the matching pattern. Each pattern has its own note with a code template, a trace, variants, mistakes and a LeetCode ladder.

| Pattern | One line | Note |
| --- | --- | --- |
| Two pointers | Two indexes move by a rule instead of checking every pair | [two-pointers](./two-pointers.md) |
| Sliding window | A moving stretch is updated instead of recomputed | [sliding-window](./sliding-window.md) |
| Prefix sums | Running totals make any range sum one subtraction | [prefix-sums](./prefix-sums.md) |
| Binary search | Throw away the half that cannot hold the answer | [binary-search](./binary-search.md) |
| Hash map patterns | Remember what you have seen | [Hash tables](../05-hash-tables.md#hash-map-patterns) |

## How to identify the pattern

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

The chart is a first guess, not a rule. Check it against a small example before coding. The hash map patterns are in [Hash tables](../05-hash-tables.md#hash-map-patterns).

| Clue words | What brute force repeats | Pattern |
| --- | --- | --- |
| "pair", "sorted", "reverse", "palindrome", "in place", "remove", "move" | Checking every pair, or shifting items again and again | [Two pointers](./two-pointers.md) |
| "subarray", "substring", "consecutive", "of size k", "longest", "shortest", "at most" | Recomputing each stretch from scratch | [Sliding window](./sliding-window.md) |
| "sum between index l and r", "many queries", "sum equals k", "pivot" | Adding up the same items again | [Prefix sums](./prefix-sums.md) |
| "sorted", "find", "first or last position", "insert position", "minimum that works", "O(log n)" | Checking items that sorting already rules out | [Binary search](./binary-search.md) |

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
- Binary search does not need an array. It needs a yes/no test that flips once (see "search on the answer").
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
| Smallest eating speed that finishes all piles in h hours | Binary search on the answer: a speed either works or it does not |
| Product of all items except the current one, no division | Prefix and suffix totals |

**Say it in the interview:** "The input is sorted and I need a pair, so instead of checking every pair I can move two pointers inwards, which takes O(n) time and O(1) space."

## How to practise

- Do one pattern at a time, easy problems first, until you can write the template without looking.
- Before coding any problem, name the pattern, the brute force and its cost, and what the pattern removes.
- Then mix problems from different patterns and identify before solving. Identifying is the skill the interview tests.

---

[Previous](../04-arrays.md) · [Index](../README.md) · [Next](./two-pointers.md)
