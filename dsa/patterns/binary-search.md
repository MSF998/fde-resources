# Binary search

*Added beyond the course lessons. Python only.*

Look at the middle of a sorted range and throw away the half that cannot hold the answer: O(log n) time, O(1) space. The templates handle the start, the loop, the move and the stop. You fill in the one test.

**Use it when:** "sorted", "find", "first or last position", "insert position", "minimum that works", "O(log n)". Confirm with: "one look at the middle tells me which half cannot hold the answer". It does not need an array, only a yes/no test that flips from no to yes exactly once.

## Pick the template first

| Question | Template | Start | Loop | Move |
| --- | --- | --- | --- | --- |
| Is the value there? Return its index | 1. Exact | `low = 0`, `high = len - 1` | `while low <= high` | `low = mid + 1` or `high = mid - 1` |
| First position where something is true (insert position, first or last occurrence) | 2. Boundary | `low = 0`, `high = len` | `while low < high` | `low = mid + 1` or `high = mid` |
| Smallest value that works (no array given) | 3. On the answer | `low = smallest possible`, `high = biggest possible` | `while low < high` | `low = mid + 1` or `high = mid` |

**Stop:** template 1 stops when `low > high` (not found, return -1). Templates 2 and 3 stop when `low == high`, and that value is the answer.

## The rules that stop most bugs

1. **Do not mix the two loop styles.** `low <= high` goes with `high = mid - 1`. `low < high` goes with `high = mid`. Mixing them loops forever.
2. **Always move past `mid` or onto it, never leave it as is.** `low = mid` can loop forever.
3. **Boundary and answer searches: `high` is a valid answer.** That is why `high = len(nums)` in template 2.
4. **`mid = (low + high) // 2`** is safe in Python (no overflow).
5. **The test must flip once.** If it can go no, yes, no, binary search does not apply.
6. **After a boundary search, check the result is real:** `i < len(nums) and nums[i] == target`.

## Template 1: exact value

```python
def search(nums, target):
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:                  # core logic: compare with the middle
            return mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```

Trace: find 9 in `[1,3,5,7,9,11]`. `low=0, high=5`, `mid=2` (5, too small, `low=3`). Then `mid=4` (9, found).

## Template 2: boundary (first index where `nums[i] >= target`)

Most interview binary searches are this one.

```python
def lower_bound(nums, target):
    low, high = 0, len(nums)                     # len(nums) means "none are big enough"
    while low < high:
        mid = (low + high) // 2
        if nums[mid] < target:                   # core logic: is mid too small?
            low = mid + 1
        else:
            high = mid                           # mid might be the answer, keep it
    return low
```

- **Search Insert Position (35):** return `lower_bound(nums, target)`.
- **First and Last Position (34):** first is `lower_bound(nums, target)`, last is `lower_bound(nums, target + 1) - 1`. Check the first position holds the target, otherwise return `[-1, -1]`.
- Python's `bisect.bisect_left(nums, target)` is this function. Know how to write it by hand, then use `bisect` when allowed.

## Template 3: search on the answer

You are looking for the smallest value that works, and a bigger value always keeps working. Binary search the value itself.

```python
def min_eating_speed(piles, h):                  # Koko Eating Bananas (875)
    def can_finish(speed):                       # core logic: the yes/no test
        return sum((p + speed - 1) // speed for p in piles) <= h

    low, high = 1, max(piles)                    # high always works
    while low < high:
        mid = (low + high) // 2
        if can_finish(mid):
            high = mid                           # works: try smaller
        else:
            low = mid + 1                        # too slow: go bigger
    return low
```

Same loop as template 2. Only the test changes. Recognise it by "minimum (or maximum) something such that it is possible", with a check you can write in O(n).

## Variants

- **Rotated sorted array** (33, 153): one half is always sorted. Decide which half, then check whether the target falls inside it.
- **Peak element** (162): compare `nums[mid]` with `nums[mid + 1]` to know which side holds a peak.
- **Square root** (69): search on the answer, test `mid * mid <= x`.

## Common mistakes

- Mixing `low <= high` with `high = mid`, or `low = mid` with anything.
- Starting `high` at `len(nums) - 1` in a boundary search, so "not found" cannot be returned.
- Using it on unsorted input, or on a test that does not flip exactly once.
- Not checking the found position actually equals the target.

## Interview line

"The input is sorted, so each look at the middle lets me discard half the range. That is O(log n) time with O(1) space. I will use the boundary form so duplicates and not-found cases fall out of the same loop."

## LeetCode ladder

| Level | Problem | Template |
| --- | --- | --- |
| Easy | [704. Binary Search](https://leetcode.com/problems/binary-search/) | 1 |
| Easy | [35. Search Insert Position](https://leetcode.com/problems/search-insert-position/) | 2 |
| Easy | [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) | 3 |
| Medium | [34. Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) | 2, run twice |
| Medium | [875. Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | 3 |
| Medium | [153. Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) | 2 style, compare with the right end |
| Medium | [33. Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | 1 with a sorted-half check |
| Medium | [162. Find Peak Element](https://leetcode.com/problems/find-peak-element/) | 2 style, no sorted array |

---

[Previous](./prefix-sums.md) · [Index](../README.md)
