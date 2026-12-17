# Coding interviews

## Interview cheat sheet

Source: the course's interview cheat sheet PDF (from the Data Structures + Algorithms course), condensed.

### What interviewers look for

- **Analytic skills:** how you think through and break down a problem.
- **Coding skills:** clean, simple, organised, readable code.
- **Technical knowledge:** the fundamentals of the role.
- **Communication:** how you explain and whether you fit the culture.
- Three pillars of good code: readable, time complexity, space complexity.

### Step by step through a problem

1. Write the key points at the top (for example "sorted array") and confirm all the details.
2. Confirm the inputs and outputs.
3. Find the main goal: is it time, space or memory?
4. Ask questions, but not too many.
5. Start with the naive brute force approach. Say it aloud, no need to code it.
6. Explain why it is not the best (for example O(n^2) or worse, hard to read).
7. Walk through the approach and look for repetition, unnecessary work and the **bottleneck** (the part with the biggest Big O). Check that you used every piece of information the interviewer gave.
8. Before coding, write the steps you will follow.
9. Modularise from the start: small functions, comments only where needed.
10. Start coding, easy part first. If you forget a method, make up a function name and move on. Never begin a whiteboard unsure how it will work.
11. Think about breaking it. Never assume the input is good. Write comments for the checks you would add, then say you would now write tests to make it fail (you do not need to write them).
12. Use readable names, not i and j.
13. Test: no params, 0, missing values, null, huge arrays, async code. Ask whether you can assume things. Look for repetition.
14. Finish by saying how you would improve it: other approaches, readability, performance, what you would look up.
15. Expect follow ups, for example input too large for memory or arriving as a stream (common at Google). The usual answer is divide and conquer: process chunks, write results to disk, combine later, distributed if needed.

### Good code checklist

- It works.
- Good use of data structures.
- No repetition (DRY, code reuse).
- Modular: readable, maintainable, testable.
- Better than O(n^2) where possible. Two separate loops beat two nested loops.
- Low space complexity. Recursion can overflow the stack, and copying big arrays can exceed memory.

### Heuristics to improve a solution

- Hash maps are usually the way to improve time complexity.
- Sorted array: use binary search for O(log n). Divide and conquer means splitting the data into smaller chunks and repeating on a subset.
- Try sorting the input.
- Precomputed data (for example sorted) and hash tables are the best optimisations.
- Time vs space trade off: spend a little extra memory (a hash table) to get faster runtime.
- Follow any hint the interviewer gives you.
- Always communicate your thought process. Finishing fast matters less than showing every step.

**Interview line:** "I restate the problem and the inputs and outputs, give the brute force version and its cost, find the bottleneck, improve it (often with a hash map, sorting or binary search), code it in small named functions, then test edge cases and talk through trade offs."

**LeetCode after this topic:** [1. Two Sum](https://leetcode.com/problems/two-sum/) (Easy). Walk it through the 15 steps out loud: clarify, examples, brute force, optimize, test.

## Solving problems in coding interviews

Source: 8 lessons from the interview section (overview, what companies look for, what you need, the Google interview exercise, a worked problem in two parts, a review and a summary). The Google interview video itself is a separate 24 minute video and is not in the transcripts.

### What the interview is really testing

- The company wants to know whether you can solve its problems and be worth more than your salary. A genius who cannot communicate or writes unreadable code does not get hired.
- Four things are assessed: analytic skills (hear your thinking from not knowing to solving), coding skills (clean, organised, readable), technical knowledge (do you understand the pros and cons, not just memorised answers) and communication (fit with a team).
- Companies know nobody memorises everything. They want people who know that data structures and algorithms exist, when to use which and why, and who can find answers.
- Interviewers can tell memorising the week before from real understanding. Do not memorise problems: it is a gamble on getting a question you have seen. Build fundamentals instead.
- Problem solving is a muscle you can train.

### What you need to learn

- A limited core list of data structures and algorithms (arrays, trees, stacks, graphs and more) covers about 90% of problems. Like learning a language, learn what is used most, not the whole dictionary.
- Interviews check that you prepared and can succeed in the company's system. Learn each structure: when and why to use it, how to implement it and solve problems with it, and compare solutions by readability, time and space using Big O.
- Use the [cheat sheet](#interview-cheat-sheet) and its 15 steps throughout.

### Worked problem: do two arrays share an item?

**Question:** given two arrays, return true if they have any common item, otherwise false. Example: \[a, b, c, x\] and \[z, y, i\] gives false. \[a, b, c, x\] and \[z, y, x\] gives true.

**Steps 1 to 4 (clarify):**

- Write the examples and expected output at the top. Two inputs, one boolean output.
- Ask whether the inputs are always arrays and how large they can get. If the arrays never exceed five items, Big O barely matters. Here: always arrays, unlimited size, return only true or false.
- Is time or space more important? Here: the most efficient function.
- Do not jump straight into code, even if you have seen the problem. Explain the approach first so the interviewer can correct a misunderstanding early. Do not over ask either, there is a time limit.

**Steps 5 and 6 (brute force):** compare every item of array 1 with every item of array 2 using nested loops. Say it aloud first. Coding it is optional.

- Time: **O(a \* b)** (the two arrays can have different sizes, so not O(n^2) unless they match). Space: O(1).

**Steps 7 and 8 (find the bottleneck and plan):** the nested loop repeats work. A common pattern for nested loops is a hash table.

1. Loop through array 1 and build a hash table whose keys are the items (for example a: true, b: true).
2. Loop through array 2 and check whether each item exists as a key in that table.

- Two separate loops instead of nested ones: time **O(a + b)**. Space becomes **O(a)** because the table holds array 1.

**Step 10 (code it):** build the map (look up the key with the item itself, array1\[i\], not the index i, which was a mistake caught in the lesson), then loop through array 2 and return true on the first hit, else return false. Test with a match, no match and repeated items.

**Steps 11 to 13 (break it):**

- Tried: duplicates, numbers instead of strings, an empty array, null inside an array. All behaved.
- Fails: no second argument (error) and null as the second argument (you cannot read the length of null). Say you would add input checks (if statements) and unit tests. Describing them is enough, you do not have to code them.
- Naming: i and j are fine as loop indexes, but meaningful parameter names (userArray, itemsArray) and a name like tally instead of map read better.

**Step 14 (improve):**

- The hash table approach only works cleanly for values usable as keys (strings, numbers, booleans), not arbitrary objects, in many languages.
- A one line version with built-ins ("is any item of array 1 contained in array 2?") is more readable. Note it is still nested work under the hood (the contains check scans array 2), so it is O(a \* b) time like the brute force. Readability can still win on a team that knows the language.
- The Google interview solution in the review lesson uses a single loop with a hash set for the better approach. Practice both versions in your own language.

**Step 15 (follow ups):** compare time against space. The hash approach is faster but uses extra memory, so if memory is limited or expensive, say so. For input too big for memory, see the divide and conquer note in the [cheat sheet](#step-by-step-through-a-problem).

**Modularise:** split into small single purpose functions, for example one that maps an array to a hash table and one that compares an array against the table. Long unreadable code costs companies money because many developers work on it, and small functions are easier to test.

### Takeaways

- Think out loud and communicate your steps. Finishing fast matters less. Even if time runs out, showing clear reasoning earns credit.
- The pattern for optimising: brute force first, name the bottleneck, trade space for time (hash map, sorting, binary search).

**Interview line:** "I clarify inputs, outputs and constraints, state the brute force and why it is O(a \* b), then use a hash set to make it O(a + b) at the cost of O(a) space, code it in small functions, and finish by testing edge cases and discussing the time and space trade off."

### Quick Q&A

| Question | Short answer |
| --- | --- |
| Two arrays: any common item? | Brute force nested loops O(a \* b), or put array 1 in a hash set and scan array 2 for O(a + b) time and O(a) space. |
| Why not call it O(n^2) for the nested version? | The arrays can have different lengths, so use O(a \* b). |
| Why start with brute force? | It proves you can solve it, gives a baseline to improve and an answer if time runs out. |
| Why not code immediately? | Explaining first exposes misunderstandings. Preparation makes the whiteboard go better. |
| What did the optimised version cost? | Extra memory: O(a) space instead of O(1). |
| How do you show you thought about edge cases without coding them? | List the checks (missing or null inputs), say you would add them and unit test, and ask what you may assume. |

**LeetCode after this topic:** [349. Intersection of Two Arrays](https://leetcode.com/problems/intersection-of-two-arrays/) (Easy). It is the common-item problem: brute force O(a\*b), then a hash set for O(a+b).

---

[Previous](./01-big-o.md) · [Index](./README.md) · [Next](./03-data-structures.md)
