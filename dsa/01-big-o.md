# Big O

Source: Big O section, 22 lesson transcripts. Three lessons in the numbering (004, 009, 011) are exercise videos with no transcript, so they are not covered.

## Why it matters

- Any coder can solve a problem given time. What matters is how well. Big O (asymptotic analysis) measures that and is asked in interviews at big companies.
- Good code has two parts: **readable** (clean, others can understand it) and **scalable** (measured with Big O).

## What Big O measures

- Timing a function in milliseconds is not a fair comparison. It changes with the CPU, other programs and language, so "mine took 3.2 s, yours 1.5 s" proves nothing.
- Big O counts **how many operations grow as the input grows**, independent of the machine. Each operation costs time, so fewer steps as input grows means it scales better.
- Demo: a find-Nemo loop over an array took about 0 ms for 1 item and 10 items, 0.5 ms for 100, 7 ms for 1,000, 46 ms for 10,000 and about 3.4 s for 100,000 items.
- The letter n is just a label for input size. Any letter works.

## Complexities covered

| Notation | Name | Example from the course | Rating on the course's chart |
| --- | --- | --- | --- |
| O(1) | Constant | Read the first item. Printing two items is O(2), which rounds to O(1) | Excellent |
| O(n) | Linear | One loop over the input (find Nemo, compress each box) | Fair |
| O(n^2) | Quadratic | Nested loops, such as printing all pairs of an array | Horrible |
| O(n!) | Factorial | A nested loop added for every input. You will almost never see it | Worst |

- O(log n) (searching), O(n log n) (sorting) and O(2^n) (recursion) are named in the cheat sheet but deferred to the data structures and algorithms sections.

## The four rules

1. **Worst case.** Big O always assumes the worst. Even if you add a break once Nemo is found, Nemo could be last, so it stays O(n).
2. **Remove constants.** O(2n) and O(n/2 + 1 + 100) both become O(n). Scale is what matters, and a steeper straight line is still linear. The only numbers you keep in notation are in O(1), O(n^2) and O(2^n).
3. **Different inputs, different variables.** Two loops over two different arrays are O(a + b), not O(n). If they are nested it is O(a \* b).
   - Steps one after another: add. Nested steps: multiply.
4. **Drop non-dominant terms.** O(n + n^2) becomes O(n^2). At large input the biggest term swamps the rest (500 squared is 250,000 against 1,500 for 3 x 500).

- Counting every line (the "fun challenge" exercises gave 3 + 4n and 4 + 5n) shows where the rules come from. In an interview you apply the rules and state one simple answer, because conventions on counting assignments differ.
- What costs time: operations, comparisons, looping, and calls to outside functions. Iterating half a collection is still O(n).
- Three nested loops is almost always a sign you are doing something wrong.

## Space complexity

- Same notation, applied to memory. Runtime memory has the **heap** (variables and values) and the **stack** (function calls).
- Count **additional** space only. The input itself is not counted.
- Space comes from variables, data structures (arrays, objects, hash tables), function calls and allocations.
- Example: a function that loops and prints "boo" with only a loop counter is O(1) space. A function that builds a new array of n "hi" strings is O(n) space.
- The three pillars of good code: **readable, fast (time complexity), memory efficient (space complexity)**. There is usually a trade off between speed and memory.

## Using it in real decisions

- Array methods have a cost: reading an index is O(1), but adding or removing at the start is O(n) (explained in the arrays lessons later). Every data structure has different costs for search, insert and delete, which is how you choose between them (see bigocheatsheet.com). Data structures store data, algorithms are how you use them.
- Twitter exercise: first and last tweet from an array is O(1) (index 0 and length minus 1). Comparing every tweet against every other is O(n^2), which is expensive for a user with many tweets, so raise it and change how the data is stored.
- Does getting the length cost O(n)? It depends on the language. Many store it alongside the array, so it is O(1). Know how your language implements it.
- Loop syntax (counter loop, for-each) changes readability, not complexity.

## Judgment

- Big O does not say O(n) is always better than O(n^2). The input must be large enough to matter. If the input is always 7 items, a simpler linear approach can beat a clever constant time one.
- "Premature optimization is the root of all evil": readability and shipping speed can matter more, for example at an early startup. Good engineers balance runtime, memory and readability.

**Interview line:** "I describe cost as how operations grow with input size, take the worst case, drop constants and smaller terms, use different variables for different inputs, and add sequential steps but multiply nested ones. Then I state the space cost and the trade off between time and memory."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not just time the function? | Time depends on the machine and language. Big O counts operations as input grows. |
| What is the Big O of two loops one after another over the same array? | O(2n), which simplifies to O(n). |
| And over two different arrays? | O(a + b). Nested: O(a \* b). |
| Is O(n + n^2) the same as O(n^2)? | Yes, drop the non-dominant term. |
| Why does an early break not change Big O? | Big O describes the worst case, where the item is last. |
| What counts toward space complexity? | Extra memory the function allocates (variables, new structures, call stack), not the input. |
| Time vs space trade off? | Using more memory (for example a lookup table) can make code faster, and saving memory often costs speed. |

**LeetCode after this topic:** [217. Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) (Easy). Write the O(n^2) nested-loop version, the O(n log n) sort version and the O(n) hash set version, and state the time and space of each.

---

[Index](./README.md) · [Next](./02-interviews.md)
