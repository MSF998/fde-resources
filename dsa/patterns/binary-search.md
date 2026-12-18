# Binary search

*Added beyond the course lessons.*

Look at the middle of a sorted range and throw away the half that cannot hold the answer. O(log n) time and O(1) space, instead of O(n) for a scan.

## When to use it

- Clue words: "sorted", "find", "first or last position", "insert position", "minimum that works", "O(log n)".
- Confirm with: "one look at the middle tells me which half cannot hold the answer".
- It does not need an array. It needs a yes/no test that flips from no to yes exactly once (see "search on the answer").

## Template 1: find an exact value

Keep `low` and `high` as the range still possible. While the range is not empty, check the middle.

```js
function binarySearch(nums, target) {
  let low = 0;
  let high = nums.length - 1;
  while (low <= high) {
    const mid = low + Math.floor((high - low) / 2);
    if (nums[mid] === target) return mid;
    if (nums[mid] < target) low = mid + 1;
    else high = mid - 1;
  }
  return -1;
}
```

Trace: find 9 in `[1,3,5,7,9,11]`.

| low | high | mid | nums[mid] | Move |
| --- | --- | --- | --- | --- |
| 0 | 5 | 2 | 5 | too small, low = 3 |
| 3 | 5 | 4 | 9 | found |

## Template 2: find a boundary (first position that works)

Most interview binary searches are this one. Find the **first index where `nums[i] >= target`**. The answer might be one past the end, so `high` starts at `length`.

```js
function lowerBound(nums, target) {
  let low = 0;
  let high = nums.length;               // one past the end is a valid answer
  while (low < high) {
    const mid = low + Math.floor((high - low) / 2);
    if (nums[mid] < target) low = mid + 1;
    else high = mid;                     // mid might be the answer, keep it
  }
  return low;
}
```

- **Search Insert Position (35):** return `lowerBound(nums, target)`.
- **First and Last Position (34):** first is `lowerBound(nums, target)`, last is `lowerBound(nums, target + 1) - 1`. Check that the first position actually holds the target, otherwise return `[-1, -1]`.

The differences to remember: `low < high` not `<=`, `high = mid` not `mid - 1`, and `high` starts at `length`.

## Template 3: search on the answer

The array is not given. You are looking for the smallest value of something that works, and a bigger value always keeps working. Binary search the value itself.

```js
// Koko Eating Bananas (LeetCode 875): the smallest speed that finishes in h hours
function minEatingSpeed(piles, h) {
  const canFinish = (speed) =>
    piles.reduce((hours, p) => hours + Math.ceil(p / speed), 0) <= h;

  let low = 1;
  let high = Math.max(...piles);        // eating the biggest pile each hour always works
  while (low < high) {
    const mid = low + Math.floor((high - low) / 2);
    if (canFinish(mid)) high = mid;     // works: try smaller
    else low = mid + 1;                 // too slow: need faster
  }
  return low;
}
```

Same loop as template 2. Only the test changes. O(n log m) for n piles and a maximum pile of m.

Recognise it by the question shape: "minimum something such that it is possible", "maximum something such that it is possible", with a check you can write in O(n).

## Variants

- **Rotated sorted array** (33, 153): one half is always sorted. Decide which half, then check whether the target falls inside it.
- **Peak element** (162): compare `nums[mid]` with `nums[mid + 1]` to know which side holds a peak.
- **Square root** (69): binary search the answer, test `mid * mid <= x`.

## Common mistakes

- Mixing the two loop styles: `low <= high` with `high = mid` loops forever.
- Infinite loop from `low = mid` instead of `mid + 1`.
- Wrong starting `high` in the boundary version (it must allow "not found" as `length`).
- Using it on unsorted input, or on a test that does not flip exactly once.
- Computing `mid` as `(low + high) / 2` in languages with overflow. `low + (high - low) / 2` is safe everywhere.
- Forgetting to check that the boundary actually equals the target.

## Interview line

"The input is sorted, so each look at the middle lets me discard half the range. That is O(log n) time with O(1) space. I will use the boundary form so duplicates and not-found cases fall out of the same loop."

## LeetCode ladder

| Level | Problem | What it practises |
| --- | --- | --- |
| Easy | [704. Binary Search](https://leetcode.com/problems/binary-search/) | Template 1 |
| Easy | [35. Search Insert Position](https://leetcode.com/problems/search-insert-position/) | Template 2 |
| Easy | [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) | Search on the answer |
| Medium | [34. Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) | Run the boundary search twice |
| Medium | [875. Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | Template 3 |
| Medium | [153. Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) | Decide which half to drop |
| Medium | [33. Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | Rotated, with a target |
| Medium | [162. Find Peak Element](https://leetcode.com/problems/find-peak-element/) | Binary search without a sorted array |

---

[Previous](./prefix-sums.md) · [Index](../README.md)
