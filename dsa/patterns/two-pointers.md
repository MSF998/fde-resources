# Two pointers

*Added beyond the course lessons. Python only.*

Two indexes move by a rule instead of checking every pair: O(n) time, O(1) extra space instead of O(n^2). The templates below handle the pointer mechanics (start, loop, move, stop). You fill in the one marked line of core logic.

**Use it when:** "pair", "sorted", "reverse", "palindrome", "in place", "remove", "move", "merge". Confirm with: "after this comparison I know which pointer to move and what I can safely skip".

## Cheat sheet

| Shape | Start | Loop while | Each step | Stop |
| --- | --- | --- | --- | --- |
| Opposite ends | `left = 0`, `right = len - 1` | `left < right` | Move `left` up or `right` down | Pointers meet or cross |
| Read and write | `write = 0`, `read` loops over everything | `for read in range(len(nums))` | `read` always moves, `write` moves only when you keep an item | `read` reaches the end. `write` is the new length |
| Two arrays | `i = 0`, `j = 0` | `i < len(a) and j < len(b)` | Move the pointer whose item you took | One array runs out, then copy the rest of the other |

## The rules that stop most bugs

1. **Every iteration moves at least one pointer**, otherwise the loop never ends.
2. **Pair of two different items: `left < right`.** Use `<=` only when a single middle item can be the answer.
3. **Empty and one-item input:** `right = -1` for an empty list, so `left < right` is false and the loop is skipped. Check this once with `[]` and `[x]`.
4. **After the loop,** decide what "not found" returns (`None`, `[]`, `-1`) or what the leftover pointers mean (the new length, the tail to copy).
5. **Inside an inner `while` that moves a pointer, repeat the bound check** (`left < right`) so it cannot run past the other pointer.
6. **In place:** modify the list you were given and return nothing, unless the question asks for a length.

## Template 1: opposite ends

Sorted pair sum, palindrome, reverse, container with most water.

```python
def solve(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]       # core logic: look at both ends
        if total == target:
            return [left, right]
        if total < target:
            left += 1                          # need bigger: move the small side up
        else:
            right -= 1                         # need smaller: move the big side down
    return None                                # pointers met, no answer
```

- Swap-style (reverse in place): do the swap, then `left += 1; right -= 1` together.
- Skipping junk (valid palindrome): `while left < right and not nums[left].isalnum(): left += 1`, same for `right`, then compare.
- Why moving is safe: if the smallest plus the largest is too small, the smallest plus anything else is smaller still, so the smallest can never be part of the answer.

## Template 2: read and write

Remove duplicates, remove an item, move zeroes, partition.

```python
def solve(nums):
    write = 0
    for read in range(len(nums)):
        if keep(nums, read, write):            # core logic: should this item stay?
            nums[write] = nums[read]
            write += 1
    return write                               # new length: nums[:write] is the result
```

- **Sorted duplicates:** keep when `write == 0 or nums[read] != nums[write - 1]`.
- **Remove a value:** keep when `nums[read] != val`.
- **Move zeroes:** keep when `nums[read] != 0`, then after the loop fill the rest with `nums[write:] = [0] * (len(nums) - write)`.
- Invariant to say out loud: everything before `write` is the finished answer, everything between `write` and `read` is junk.

## Template 3: two sorted arrays (merge)

```python
def merge(a, b):
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:                       # core logic: which goes next?
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    out.extend(a[i:])                          # at most one of these has items left
    out.extend(b[j:])
    return out
```

- Loop with `and`, then copy the tail. That avoids checking "has one run out?" inside the loop.
- `<=` takes from `a` on a tie, which keeps equal items in their original order.
- **Merge into `nums1` that has spare room at the end (LeetCode 88):** fill from the back so nothing you still need is overwritten.

```python
def merge_in_place(nums1, m, nums2, n):
    i, j, k = m - 1, n - 1, m + n - 1
    while j >= 0:                              # when nums2 is used up, nums1's rest is already placed
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[k] = nums1[i]; i -= 1
        else:
            nums1[k] = nums2[j]; j -= 1
        k -= 1
```

## Variants

- **3Sum:** sort, loop `i` over the first item, run template 1 on `i + 1 .. end` for the other two. Skip a repeated `nums[i]`. After a hit, move both pointers and skip repeats. O(n^2).
- **Container With Most Water:** template 1. Move the pointer at the shorter side, because keeping it can never give a bigger area.
- **Sort Colors:** three pointers (`low`, `mid`, `high`) partition 0s, 1s and 2s in one pass. Loop `while mid <= high`, and do not advance `mid` after swapping with `high`.
- **Fast and slow (linked lists and cycles):** `slow` moves one step, `fast` moves two, and they meet if there is a cycle.

## Common mistakes

- `left <= right` in a pair problem, so an item gets paired with itself.
- A branch that moves no pointer, so the loop never ends.
- Opposite ends on unsorted input where moving a pointer has no justification. Use a hash map.
- Reading `nums[write - 1]` when `write` is 0.
- Returning the list when the question wants the new length (or the reverse).

## Interview line

"The input is sorted, so after comparing the two ends I know which side to move and what to discard. That gives O(n) time and O(1) space instead of checking all pairs."

## LeetCode ladder

| Level | Problem | Template |
| --- | --- | --- |
| Easy | [344. Reverse String](https://leetcode.com/problems/reverse-string/) | 1 |
| Easy | [125. Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) | 1, skipping junk |
| Easy | [283. Move Zeroes](https://leetcode.com/problems/move-zeroes/) | 2 |
| Easy | [26. Remove Duplicates from Sorted Array](https://leetcode.com/problems/remove-duplicates-from-sorted-array/) | 2 |
| Easy | [88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | 3, from the back |
| Medium | [167. Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) | 1 |
| Medium | [11. Container With Most Water](https://leetcode.com/problems/container-with-most-water/) | 1, move the shorter side |
| Medium | [15. 3Sum](https://leetcode.com/problems/3sum/) | Fix one, then 1 |
| Medium | [75. Sort Colors](https://leetcode.com/problems/sort-colors/) | Three pointers |

Unsorted two-sum is a hash map, not two pointers: [1. Two Sum](https://leetcode.com/problems/two-sum/) is in [Hash tables](../05-hash-tables.md#hash-map-patterns).

---

[Previous](./README.md) · [Index](../README.md) · [Next](./sliding-window.md)
