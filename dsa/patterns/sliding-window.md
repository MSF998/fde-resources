# Sliding window

*Added beyond the course lessons.*

Keep a stretch of neighbouring items and update it as it moves, instead of recomputing each stretch. Recomputing every window is O(n x k). Sliding is O(n).

## When to use it

- Clue words: "subarray", "substring", "consecutive", "of size k", "longest", "shortest", "at most".
- The answer is **contiguous**. A subsequence can skip items, so this does not fit.
- Confirm with: "growing moves the window one way (towards breaking the rule, or towards meeting it) and shrinking moves it back".
- Does not fit when shrinking does not reliably undo growing, for example a sum rule with negative numbers. Use [prefix sums with a map](../05-hash-tables.md#hash-map-patterns) instead.

## Template: fixed size k

Add the item entering, subtract the item leaving.

```js
function maxSumOfK(nums, k) {
  let sum = 0;
  for (let i = 0; i < k; i++) sum += nums[i];   // first window
  let best = sum;
  for (let i = k; i < nums.length; i++) {
    sum += nums[i] - nums[i - k];               // enter i, leave i-k
    best = Math.max(best, sum);
  }
  return best;
}
```

Trace: `[2,1,5,1,3,2]`, k=3. The windows sum to 8, 7, 9, 6. Best is 9.

## Template: variable size

Grow the right end every step. While the window breaks the rule, shrink the left end. Record the best valid window.

```js
// Longest substring without repeating characters (LeetCode 3)
function lengthOfLongestSubstring(s) {
  const inWindow = new Set();
  let left = 0;
  let best = 0;
  for (let right = 0; right < s.length; right++) {
    while (inWindow.has(s[right])) {       // rule broken: shrink
      inWindow.delete(s[left]);
      left++;
    }
    inWindow.add(s[right]);
    best = Math.max(best, right - left + 1);
  }
  return best;
}
```

Trace: `abcabcbb`.

| right | Char | Window after | Length |
| --- | --- | --- | --- |
| 0 | a | `a` | 1 |
| 1 | b | `ab` | 2 |
| 2 | c | `abc` | 3 |
| 3 | a | drop a, window `bca` | 3 |
| 4 | b | drop b, window `cab` | 3 |
| 5 | c | drop c, window `abc` | 3 |
| 6 | b | drop a, b, window `cb` | 2 |
| 7 | b | drop c, b, window `b` | 1 |

The answer is 3.

```js
// Shortest subarray with sum >= target, all numbers positive (LeetCode 209)
function minSubArrayLen(target, nums) {
  let left = 0;
  let sum = 0;
  let best = Infinity;
  for (let right = 0; right < nums.length; right++) {
    sum += nums[right];
    while (sum >= target) {                // rule met: record, then shrink
      best = Math.min(best, right - left + 1);
      sum -= nums[left++];
    }
  }
  return best === Infinity ? 0 : best;
}
```

Notice the two templates differ in *where* the record goes. For "longest", record after the window is valid. For "shortest", record inside the loop while it is valid.

## Why it is O(n)

The `while` inside the `for` looks like O(n^2), but `left` only ever moves forward. Each item enters once and leaves once, so the total moves are at most 2n.

## Variants

- **Count-based windows:** keep a map of letter counts and a counter for how many conditions are met (Permutation in String, Minimum Window Substring).
- **Allowed number of changes:** the window is valid while `windowSize - mostCommonCount <= k` (Longest Repeating Character Replacement), or while the number of zeros is at most k (Max Consecutive Ones III).
- **Window of a max or min:** needs a deque to keep the largest item at the front (Sliding Window Maximum, hard).

## Common mistakes

- Using `if` where the shrink needs a `while`, so the window stays invalid.
- Recording the best answer at the wrong moment (before shrinking vs after).
- Off-by-one on window size: it is `right - left + 1`.
- Applying the pattern to negative numbers with a sum rule.
- Not clearing the right thing when shrinking (deleting `s[right]` instead of `s[left]`).

## Interview line

"This is a contiguous-range question, so I keep a window and move both ends forward only. Each item enters and leaves once, so it is O(n) time, and O(k) or O(1) space for the window state."

## LeetCode ladder

| Level | Problem | What it practises |
| --- | --- | --- |
| Easy | [643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) | Fixed size |
| Medium | [3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | Variable size with a set |
| Medium | [209. Minimum Size Subarray Sum](https://leetcode.com/problems/minimum-size-subarray-sum/) | Variable size, shortest, sum rule |
| Medium | [1004. Max Consecutive Ones III](https://leetcode.com/problems/max-consecutive-ones-iii/) | At most k bad items |
| Medium | [424. Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | Window valid while changes <= k |
| Medium | [567. Permutation in String](https://leetcode.com/problems/permutation-in-string/) | Fixed size with counts |
| Hard | [76. Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | Counts and a "met" counter |

---

[Previous](./two-pointers.md) · [Index](../README.md) · [Next](./prefix-sums.md)
