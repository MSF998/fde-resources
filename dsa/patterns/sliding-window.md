# Sliding window

*Added beyond the course lessons. Python only.*

Keep a stretch of neighbouring items and update it as it moves, instead of recomputing each stretch: O(n) instead of O(n x k). The templates handle the window mechanics (start, grow, shrink, record). You fill in the marked lines of core logic.

**Use it when:** "subarray", "substring", "consecutive", "of size k", "longest", "shortest", "at most", and the answer is **contiguous** (a subsequence can skip items, so it does not fit). Confirm with: "growing moves the window one way and shrinking moves it back".

**Does not fit** a sum rule with negative numbers, because shrinking no longer lowers the sum. Use [prefix sums with a map](../05-hash-tables.md#hash-map-patterns).

## Cheat sheet

| Shape | Start | Each step | Shrink | Record | Stop |
| --- | --- | --- | --- | --- | --- |
| Fixed size k | Sum the first k items | Add `nums[i]`, subtract `nums[i - k]` | Never (the size is fixed) | After every step | `i` reaches the end |
| Variable, longest | `left = 0`, `for right in range(...)` | Add `nums[right]` to the window state | `while` the window is **invalid** | After shrinking, window is valid | `right` reaches the end |
| Variable, shortest | Same | Same | `while` the window is **valid** | Inside the shrink loop, before moving `left` | `right` reaches the end |

## The rules that stop most bugs

1. **`right` only moves forward in the `for` loop. `left` only moves forward in the `while`.** That is why it is O(n): each item enters once and leaves once.
2. **Shrink with `while`, not `if`.** One new item can force several removals.
3. **"Longest" records after the shrink. "Shortest" records inside the shrink.** This is the difference most people forget.
4. **Window size is `right - left + 1`.**
5. **When you shrink, remove `nums[left]`,** not `nums[right]`.
6. **Check size edge cases:** `k > len(nums)`, an empty input, and "no valid window" (return 0, `-1` or `None` as the question says).

## Template 1: fixed size k

```python
def solve(nums, k):
    window = sum(nums[:k])                      # first window
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]         # core logic: what enters, what leaves
        best = max(best, window)
    return best
```

Trace: `[2,1,5,1,3,2]`, k=3. The windows sum to 8, 7, 9, 6. Best is 9. Check `len(nums) >= k` first.

## Template 2: variable size, longest valid window

```python
def solve(s):
    in_window = set()                           # window state
    left = 0
    best = 0
    for right, ch in enumerate(s):
        while ch in in_window:                  # core logic: window is invalid
            in_window.remove(s[left])
            left += 1
        in_window.add(ch)
        best = max(best, right - left + 1)      # window is valid here
    return best
```

Trace: `abcabcbb`. The window grows to `abc` (3). At the next `a` it drops `a` and becomes `bca`, then `cab`, then `abc`, all length 3. Later windows are shorter. The answer is 3.

## Template 3: variable size, shortest valid window

```python
def solve(target, nums):
    left = 0
    total = 0
    best = float("inf")
    for right, x in enumerate(nums):
        total += x
        while total >= target:                  # core logic: window is valid
            best = min(best, right - left + 1)  # record before shrinking
            total -= nums[left]
            left += 1
    return 0 if best == float("inf") else best
```

Only valid for non-negative numbers.

## Variants

- **Counts in the window:** keep a `dict` or `collections.Counter` of letter counts, plus a counter for how many conditions are met (Permutation in String, Minimum Window Substring).
- **At most k bad items:** the window is valid while `bad_count <= k` (Max Consecutive Ones III), or while `window_size - most_common_count <= k` (Longest Repeating Character Replacement).
- **Max or min of the window:** needs a `collections.deque` to keep the best item at the front (Sliding Window Maximum, hard).

## Common mistakes

- `if` where the shrink needs a `while`, so the window stays invalid.
- Recording at the wrong moment (longest vs shortest, see rule 3).
- Off-by-one on window size.
- Applying the pattern to negative numbers with a sum rule.
- Removing `s[right]` instead of `s[left]` when shrinking.

## Interview line

"This is a contiguous-range question, so I keep a window and move both ends forward only. Each item enters and leaves once, so it is O(n) time, and O(k) or O(1) space for the window state."

## LeetCode ladder

| Level | Problem | Template |
| --- | --- | --- |
| Easy | [643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) | 1 |
| Medium | [3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | 2 |
| Medium | [209. Minimum Size Subarray Sum](https://leetcode.com/problems/minimum-size-subarray-sum/) | 3 |
| Medium | [1004. Max Consecutive Ones III](https://leetcode.com/problems/max-consecutive-ones-iii/) | 2, at most k bad items |
| Medium | [424. Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | 2 with counts |
| Medium | [567. Permutation in String](https://leetcode.com/problems/permutation-in-string/) | 1 with counts |
| Hard | [76. Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | 3 with counts and a "met" counter |

---

[Previous](./two-pointers.md) · [Index](../README.md) · [Next](./prefix-sums.md)
