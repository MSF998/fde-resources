# Two pointers

*Added beyond the course lessons, apart from the merge exercise in [Arrays](../04-arrays.md).*

Keep two indexes and move them by a rule, instead of checking every pair. Brute force on pairs is O(n^2). Two pointers is O(n) time and O(1) extra space.

## When to use it

- Clue words: "pair", "sorted", "reverse", "palindrome", "in place", "remove", "move", "merge".
- Confirm with: "after this comparison, I know which pointer to move and what I can safely skip".

## Three shapes

| Shape | Pointers start | Move | Typical problem |
| --- | --- | --- | --- |
| Opposite ends | Both ends | Towards each other | Pair with a target sum in a sorted array, palindrome, reverse |
| Read and write | Both at the start | Same direction, read ahead of write | Remove duplicates, move zeroes |
| Two arrays | One start in each array | Advance the one that should go next | Merge sorted arrays, intersection |

## Template: opposite ends

```js
function pairWithSum(sorted, target) {
  let left = 0;
  let right = sorted.length - 1;
  while (left < right) {
    const sum = sorted[left] + sorted[right];
    if (sum === target) return [left, right];
    if (sum < target) left++;   // need a bigger sum
    else right--;               // need a smaller sum
  }
  return null;
}
```

Trace: `[1,3,4,6,8]`, target 10.

| left | right | Sum | Move |
| --- | --- | --- | --- |
| 0 (1) | 4 (8) | 9 | too small, left up |
| 1 (3) | 4 (8) | 11 | too big, right down |
| 1 (3) | 3 (6) | 9 | too small, left up |
| 2 (4) | 3 (6) | 10 | found |

Why it is safe to skip: if 1+8 is too small, 1 plus anything left of 8 is smaller still, so 1 can never be part of the answer.

## Template: read and write

```js
// Move zeroes to the end, keep the order of the rest (LeetCode 283)
function moveZeroes(nums) {
  let write = 0;
  for (let read = 0; read < nums.length; read++) {
    if (nums[read] !== 0) {
      [nums[write], nums[read]] = [nums[read], nums[write]];
      write++;
    }
  }
}
```

`[0,1,0,3,12]` becomes `[1,3,12,0,0]`. `read` visits every item. `write` marks where the next kept item goes.

```js
// Remove duplicates from a sorted array in place (LeetCode 26). Returns the new length.
function removeDuplicates(nums) {
  let write = 1;
  for (let read = 1; read < nums.length; read++) {
    if (nums[read] !== nums[write - 1]) {
      nums[write++] = nums[read];
    }
  }
  return nums.length === 0 ? 0 : write;
}
```

## Variants

- **Merge from the back** (LeetCode 88): `nums1` has room for both arrays at its end. Filling from the front would overwrite items you still need, so fill from the back with three pointers and no extra space.

```js
function merge(nums1, m, nums2, n) {
  let i = m - 1;          // last real item of nums1
  let j = n - 1;          // last item of nums2
  let k = m + n - 1;      // last slot of nums1
  while (j >= 0) {        // once nums2 is used up, nums1's rest is already in place
    if (i >= 0 && nums1[i] > nums2[j]) nums1[k--] = nums1[i--];
    else nums1[k--] = nums2[j--];
  }
}
```

- **Sorted-merge on the same idea:** the merge exercise in [Arrays](../04-arrays.md#exercise-2-merge-two-sorted-arrays) is this pattern with a new output array.
- **Fix one, two-pointer the rest** (3Sum): sort, loop over the first item, then run opposite-end pointers on the remainder. O(n^2) instead of O(n^3). Skip repeated values to avoid duplicate answers.
- **Move the limiting side** (Container With Most Water): the area is limited by the shorter side, so moving the taller side can never help. Move the shorter one.
- **Three-way partition** (Sort Colors): `low`, `mid` and `high` pointers sort 0s, 1s and 2s in one pass.

## Common mistakes

- Using `left <= right` when you need two different items (pair problems need `left < right`).
- Forgetting to move a pointer, which loops forever.
- Using opposite ends on unsorted input where moving a pointer has no justification.
- Skipping duplicates incorrectly in 3Sum (skip after using a value, not before).
- Reading `nums[write - 1]` on an empty array.

## Interview line

"The input is sorted, so after comparing the two ends I know which side to move and what to discard. That gives O(n) time and O(1) space instead of checking all pairs."

## LeetCode ladder

| Level | Problem | What it practises |
| --- | --- | --- |
| Easy | [344. Reverse String](https://leetcode.com/problems/reverse-string/) | Opposite ends, in place (the arrays exercise, O(1) space) |
| Easy | [125. Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) | Opposite ends with skipping |
| Easy | [283. Move Zeroes](https://leetcode.com/problems/move-zeroes/) | Read and write |
| Easy | [26. Remove Duplicates from Sorted Array](https://leetcode.com/problems/remove-duplicates-from-sorted-array/) | Read and write on sorted input |
| Easy | [88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | Merge from the back |
| Medium | [167. Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) | Opposite ends, pair sum |
| Medium | [11. Container With Most Water](https://leetcode.com/problems/container-with-most-water/) | Move the limiting side |
| Medium | [15. 3Sum](https://leetcode.com/problems/3sum/) | Fix one, then two pointers, skip duplicates |
| Medium | [75. Sort Colors](https://leetcode.com/problems/sort-colors/) | Three-way partition |

Unsorted two-sum belongs to a hash map, not two pointers: [1. Two Sum](https://leetcode.com/problems/two-sum/) is in [Hash tables](../05-hash-tables.md#hash-map-patterns).

---

[Previous](./README.md) · [Index](../README.md) · [Next](./sliding-window.md)
