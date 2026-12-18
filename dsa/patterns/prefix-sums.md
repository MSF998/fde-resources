# Prefix sums

*Added beyond the course lessons. Python only.*

Precompute running totals once, then any range sum is one subtraction. Without it, each range query is O(n).

**Use it when:** "sum between index l and r", "many queries", "sum equals k", "pivot", "left sum equals right sum". Confirm with: "the array does not change between queries, and a range is one total minus another". If the array changes between queries, you need a Fenwick or segment tree, which is beyond this note.

## The rules that stop most bugs

1. **Start the prefix list with a 0.** `prefix[i]` is the sum of the first `i` items, so `prefix[0] = 0` and the list has `len(nums) + 1` entries.
2. **Sum of `l..r` inclusive is `prefix[r + 1] - prefix[l]`.** The `+ 1` is the one people forget.
3. **The leading 0 removes the special case** for ranges that start at index 0.
4. **Need only one pass?** Keep a running total instead of building the list.
5. **Negative numbers are fine here** (unlike a sliding window).

## Template 1: build once, query many

```python
from itertools import accumulate

class NumArray:
    def __init__(self, nums):
        self.prefix = [0] + list(accumulate(nums))   # prefix[i] = sum of first i items

    def sum_range(self, l, r):
        return self.prefix[r + 1] - self.prefix[l]   # O(1)
```

Trace: `[3,1,4,1,5]` gives prefix `[0,3,4,8,9,14]`. The sum of indexes 1 to 3 is `prefix[4] - prefix[1]` = 9 - 3 = 6, which is 1+4+1.

Cost: O(n) to build, O(1) per query, O(n) extra space.

## Template 2: running total in one pass

Find Pivot Index (LeetCode 724): the pivot is where the sum on the left equals the sum on the right.

```python
def pivot_index(nums):
    total = sum(nums)
    left = 0
    for i, x in enumerate(nums):
        right = total - left - x                     # core logic: compare left and right
        if left == right:
            return i
        left += x
    return -1
```

O(n) time and O(1) space.

## Variants

- **Prefix and suffix products:** Product of Array Except Self (LeetCode 238). `answer[i]` is the product of everything before `i` times everything after it. Build the "before" product left to right, then multiply by the "after" product right to left.
- **Prefix sums with a map:** a subarray sums to k when `prefix[j] - prefix[i] = k`. Store how often each prefix total has appeared and look up `total - k`. Handles negative numbers. Full pattern in [Hash tables](../05-hash-tables.md#hash-map-patterns) (LeetCode 560).
- **Treat values as +1 and -1:** map 0 to -1 and keep 1 as +1, so "equal numbers of 0 and 1" becomes "the prefix total repeats" (Contiguous Array, 525).
- **2D prefix sums:** the sum of any rectangle from four lookups (Range Sum Query 2D, 304).
- **Difference array:** the reverse idea. To add a value to a whole range many times, mark `+v` at the start and `-v` after the end, then take one prefix sum at the end (Car Pooling, 1094).

## Common mistakes

- `prefix[r] - prefix[l]` instead of `prefix[r + 1] - prefix[l]`.
- Forgetting the leading 0 and special-casing `l = 0`.
- Reaching for a sliding window on a sum rule with negative numbers.
- Using it when the array changes between queries.

## Interview line

"I'll build running totals once in O(n), so each range sum is a single subtraction in O(1). That turns q queries from O(n x q) into O(n + q)."

## LeetCode ladder

| Level | Problem | Template |
| --- | --- | --- |
| Easy | [303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/) | 1 |
| Easy | [724. Find Pivot Index](https://leetcode.com/problems/find-pivot-index/) | 2 |
| Medium | [238. Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | Prefix and suffix products |
| Medium | [560. Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) | Prefix sums with a map |
| Medium | [525. Contiguous Array](https://leetcode.com/problems/contiguous-array/) | Turn 0 into -1, then repeat a prefix |
| Medium | [304. Range Sum Query 2D - Immutable](https://leetcode.com/problems/range-sum-query-2d-immutable/) | 2D prefix sums |

---

[Previous](./sliding-window.md) · [Index](../README.md) · [Next](./binary-search.md)
