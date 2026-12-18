# Prefix sums

*Added beyond the course lessons.*

Precompute running totals once, then any range sum is one subtraction. Without it, each range query is O(n).

## When to use it

- Clue words: "sum between index l and r", "many queries", "sum equals k", "pivot", "left sum equals right sum".
- Confirm with: "the array does not change between queries, and a range is one total minus another".
- If the array changes between queries, a prefix array has to be rebuilt each time. That needs a different structure (a Fenwick or segment tree), which is beyond this note.

## Template

`prefix[i]` is the sum of the first `i` items. So `prefix[0] = 0` and the sum from index `l` to `r` (inclusive) is `prefix[r + 1] - prefix[l]`.

```js
class NumArray {
  constructor(nums) {
    this.prefix = [0];
    for (const n of nums) {
      this.prefix.push(this.prefix[this.prefix.length - 1] + n);
    }
  }

  sumRange(l, r) {
    return this.prefix[r + 1] - this.prefix[l];
  }
}
```

Trace: `[3,1,4,1,5]` gives prefix `[0,3,4,8,9,14]`. The sum of indexes 1 to 3 is `prefix[4] - prefix[1]` = 9 - 3 = 6, which is 1+4+1.

The leading 0 is what makes a range starting at index 0 work (`prefix[r+1] - prefix[0]`) without a special case.

Cost: O(n) to build, O(1) per query, O(n) extra space.

## Running total instead of an array

When you only need one pass, keep the total and compare as you go. Find Pivot Index (LeetCode 724): the pivot is where the sum on the left equals the sum on the right.

```js
function pivotIndex(nums) {
  const total = nums.reduce((a, b) => a + b, 0);
  let left = 0;
  for (let i = 0; i < nums.length; i++) {
    const right = total - left - nums[i];
    if (left === right) return i;
    left += nums[i];
  }
  return -1;
}
```

O(n) time and O(1) space.

## Variants

- **Prefix and suffix products:** Product of Array Except Self (LeetCode 238). `answer[i]` is the product of everything before `i` times everything after it. Build the "before" product left to right, then multiply by the "after" product right to left.
- **Prefix sums with a map:** a subarray sums to k when `prefix[j] - prefix[i] = k`. Store how often each prefix total has appeared and look up `total - k`. Handles negative numbers, which a sliding window cannot. Full pattern in [Hash tables](../05-hash-tables.md#hash-map-patterns) (LeetCode 560).
- **Treat values as +1 and -1:** with 0 as -1 and 1 as +1, "equal numbers of 0 and 1" becomes "the prefix total repeats" (Contiguous Array, 525).
- **2D prefix sums:** the sum of any rectangle from four lookups (Range Sum Query 2D, 304).
- **Difference array:** the reverse idea. To add a value to a whole range many times, mark `+v` at the start and `-v` after the end, then take one prefix sum at the end (Car Pooling, 1094).

## Common mistakes

- Off-by-one: using `prefix[r] - prefix[l]` when the array has a leading 0 (it should be `r + 1`).
- Forgetting the leading 0 and special-casing `l = 0`.
- Reaching for a sliding window on a sum rule with negative numbers.
- Using it when the array is changing between queries.
- Integer overflow in other languages (not an issue in JavaScript for normal sizes).

## Interview line

"I'll build running totals once in O(n), so each range sum is a single subtraction in O(1). That turns q queries from O(n x q) into O(n + q)."

## LeetCode ladder

| Level | Problem | What it practises |
| --- | --- | --- |
| Easy | [303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/) | The template |
| Easy | [724. Find Pivot Index](https://leetcode.com/problems/find-pivot-index/) | Running total, left against right |
| Medium | [238. Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | Prefix and suffix products |
| Medium | [560. Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) | Prefix sums with a map |
| Medium | [525. Contiguous Array](https://leetcode.com/problems/contiguous-array/) | Turn 0 into -1, then repeat a prefix |
| Medium | [304. Range Sum Query 2D - Immutable](https://leetcode.com/problems/range-sum-query-2d-immutable/) | 2D prefix sums |

---

[Previous](./sliding-window.md) · [Index](../README.md) · [Next](./binary-search.md)
