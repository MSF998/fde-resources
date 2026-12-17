# DSA notes

Data structures and algorithms, main points for building and interviews. Each new transcript becomes a new section.

## 1. Big O

Source: Big O section, 22 lesson transcripts. Three lessons in the numbering (004, 009, 011) are exercise videos with no transcript, so they are not covered.

### Why it matters

- Any coder can solve a problem given time. What matters is how well. Big O (asymptotic analysis) measures that and is asked in interviews at big companies.
- Good code has two parts: **readable** (clean, others can understand it) and **scalable** (measured with Big O).

### What Big O measures

- Timing a function in milliseconds is not a fair comparison. It changes with the CPU, other programs and language, so "mine took 3.2 s, yours 1.5 s" proves nothing.
- Big O counts **how many operations grow as the input grows**, independent of the machine. Each operation costs time, so fewer steps as input grows means it scales better.
- Demo: a find-Nemo loop over an array took about 0 ms for 1 item and 10 items, 0.5 ms for 100, 7 ms for 1,000, 46 ms for 10,000 and about 3.4 s for 100,000 items.
- The letter n is just a label for input size. Any letter works.

### Complexities covered

| Notation | Name | Example from the course | Rating on the course's chart |
| --- | --- | --- | --- |
| O(1) | Constant | Read the first item. Printing two items is O(2), which rounds to O(1) | Excellent |
| O(n) | Linear | One loop over the input (find Nemo, compress each box) | Fair |
| O(n^2) | Quadratic | Nested loops, such as printing all pairs of an array | Horrible |
| O(n!) | Factorial | A nested loop added for every input. You will almost never see it | Worst |

- O(log n) (searching), O(n log n) (sorting) and O(2^n) (recursion) are named in the cheat sheet but deferred to the data structures and algorithms sections.

### The four rules

1. **Worst case.** Big O always assumes the worst. Even if you add a break once Nemo is found, Nemo could be last, so it stays O(n).
2. **Remove constants.** O(2n) and O(n/2 + 1 + 100) both become O(n). Scale is what matters, and a steeper straight line is still linear. The only numbers you keep in notation are in O(1), O(n^2) and O(2^n).
3. **Different inputs, different variables.** Two loops over two different arrays are O(a + b), not O(n). If they are nested it is O(a \* b).
   - Steps one after another: add. Nested steps: multiply.
4. **Drop non-dominant terms.** O(n + n^2) becomes O(n^2). At large input the biggest term swamps the rest (500 squared is 250,000 against 1,500 for 3 x 500).

- Counting every line (the "fun challenge" exercises gave 3 + 4n and 4 + 5n) shows where the rules come from. In an interview you apply the rules and state one simple answer, because conventions on counting assignments differ.
- What costs time: operations, comparisons, looping, and calls to outside functions. Iterating half a collection is still O(n).
- Three nested loops is almost always a sign you are doing something wrong.

### Space complexity

- Same notation, applied to memory. Runtime memory has the **heap** (variables and values) and the **stack** (function calls).
- Count **additional** space only. The input itself is not counted.
- Space comes from variables, data structures (arrays, objects, hash tables), function calls and allocations.
- Example: a function that loops and prints "boo" with only a loop counter is O(1) space. A function that builds a new array of n "hi" strings is O(n) space.
- The three pillars of good code: **readable, fast (time complexity), memory efficient (space complexity)**. There is usually a trade off between speed and memory.

### Using it in real decisions

- Array methods have a cost: reading an index is O(1), but adding or removing at the start is O(n) (explained in the arrays lessons later). Every data structure has different costs for search, insert and delete, which is how you choose between them (see bigocheatsheet.com). Data structures store data, algorithms are how you use them.
- Twitter exercise: first and last tweet from an array is O(1) (index 0 and length minus 1). Comparing every tweet against every other is O(n^2), which is expensive for a user with many tweets, so raise it and change how the data is stored.
- Does getting the length cost O(n)? It depends on the language. Many store it alongside the array, so it is O(1). Know how your language implements it.
- Loop syntax (counter loop, for-each) changes readability, not complexity.

### Judgment

- Big O does not say O(n) is always better than O(n^2). The input must be large enough to matter. If the input is always 7 items, a simpler linear approach can beat a clever constant time one.
- "Premature optimization is the root of all evil": readability and shipping speed can matter more, for example at an early startup. Good engineers balance runtime, memory and readability.

**Interview line:** "I describe cost as how operations grow with input size, take the worst case, drop constants and smaller terms, use different variables for different inputs, and add sequential steps but multiply nested ones. Then I state the space cost and the trade off between time and memory."

### Quick Q&A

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

## 2. Interview cheat sheet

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

## 3. Solving problems in coding interviews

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
- Use the cheat sheet (section 2) and its 15 steps throughout.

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

**Step 15 (follow ups):** compare time against space. The hash approach is faster but uses extra memory, so if memory is limited or expensive, say so. For input too big for memory, see the divide and conquer note in section 2.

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

## 4. Data structures: the basics

Source: 5 lessons that open the data structures section (overview, what a data structure is, how computers store data, data structures in different languages, operations).

### Why data structures and algorithms

- A data structure is a collection of values (they can have relationships and functions applied to them). Algorithms are the steps that manipulate those values. Together they let you write programs.
- They are timeless: frameworks, libraries and syntax change, but every language, front end or game, sits on data structures and algorithms. That is why Facebook, Amazon, Netflix and Google ask about them.

### What a data structure is

- Think of containers: a backpack for books, drawers for clothes, a fridge for food. Each is specialised, and you would not store yogurt in a drawer. Likewise each data structure is specialised for what it does well.
- It is a way to organise data so it is easy to put in and take out. Programs model real life scenarios and data structures are how they organise that data.
- Arrays and hash tables are data structures. Blockchain is also just a data structure.
- There are many (the Wikipedia list is long), but only about five or six matter for interviews.
- Every one has trade offs (readability, memory, speed), which is why several exist.
- Two skills: **how to build one** and **how to use one**. Using them is more important, because they are usually pre built. The goal is picking the right structure for the problem (as with a hash table vs an array earlier).

### How computers store data

| Part | Role |
| --- | --- |
| CPU | The worker that does the calculations |
| RAM (random access memory) | Holds variables while a program runs. Fast. Lost when power is off |
| Storage (disk, flash, SSD) | Holds files and programs permanently (persistent). Slower |

- Programs are loaded from storage into RAM so the CPU can reach them quickly. We do not use storage for everything because it is slow.
- RAM is like a huge shelf of numbered **addresses**. Each address holds 1 **byte** = 8 **bits** (a bit is an on or off switch, written 1 or 0).
- A memory controller connects the CPU to every shelf, so any address can be read directly without walking past the others. That is what "random access" means.
- Locality: programs tend to use nearby addresses, and computers are faster at reading addresses close together (0 and 1 faster than 0 and 1,000).
- The **CPU cache** is a tiny, very fast memory with copies of recent data. LRU cache is a common type.
- An integer is commonly stored in 32 bits (4 bytes, 4 shelves), now often 64 bits. Another variable goes in the next block. A fixed number of bits limits the biggest number you can store. Going past that limit (for example 6 to the power of 1000) overflows or loses precision, depending on the language.
- Every data type has a set number of bits.
- A data structure is an arrangement of data in RAM and the rules for working with it. Some are stored next to each other, others spread apart, with different costs for access and writes. The aim is to minimise the work the CPU does to read and write.

### Built in structures differ by language

- Each language has built in data types (for example numbers, strings and booleans) and data structures to organise them (for example arrays and hash maps). Other languages (for example Java) offer more built in, such as linked lists, stacks and priority queues.
- If a language lacks one, you can build it yourself (for example a stack).
- The course covers the roughly 90% of structures that interviews use. Each is marked on the course's roadmap diagram.

### Operations on data structures

Each structure is good at some operations and weak at others:

| Operation | Meaning |
| --- | --- |
| Insertion | Add a new item to the collection |
| Deletion | Remove an item |
| Traversal | Visit each item exactly once to process it |
| Searching | Find where an item is, if it exists |
| Sorting | Put items in order |
| Access | Get an item from the structure |

- bigocheatsheet.com lists, for each structure, the average and worst case cost of access, search, insertion and deletion. About half the table is trees and tree variations. Use it, with Big O, to decide which structure fits a problem.

**Interview line:** "A data structure is a way of arranging data in memory with defined operations. Each has different costs for access, search, insert and delete, so I choose by which operations the problem needs most and what trade off in time, memory and readability I can accept."

### Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a data structure? | A specialised way to organise a collection of values so you can store and retrieve them efficiently. |
| Data structure vs algorithm? | The structure holds the data, the algorithm is the steps that process it. |
| RAM vs storage? | RAM is fast and temporary, storage is slower and persistent. The CPU runs programs from RAM. |
| Why is it called random access memory? | Any address can be reached directly, without stepping through the others. |
| What is a bit, a byte and an address? | A bit is a 1 or 0. A byte is 8 bits. An address is the numbered location of a byte in RAM. |
| What operations do you compare structures on? | Access, search, insertion, deletion (plus traversal and sorting). |
| How do you pick the right one? | Match the operations the problem uses most to the structure's Big O for them, then weigh time, memory and readability. |

**LeetCode after this topic:** [1480. Running Sum of 1d Array](https://leetcode.com/problems/running-sum-of-1d-array/) (Easy). Pure traversal and access: one pass, O(n) time.

## 5. Arrays

Source: 10 lessons (Arrays intro, static vs dynamic, implementing an array, strings and arrays, reverse a string, merge sorted arrays, review). Lessons 003, 011 had no transcript.

**What an array is**

- Items stored one after another (contiguous memory), accessed by index starting at 0. Smallest memory footprint of any data structure, fewest rules.
- Best when you just store and iterate, or know the index you need.
- Example sizing: 4 items x 4 bytes (32-bit) = 16 bytes. (The lesson says "20 or 16"; 16 is right.)

**Big O of array operations**

| Operation | Time | Why |
| --- | --- | --- |
| Access by index | O(1) | Computer knows the start address and index |
| Append | O(1)\* | Writes at the end, no looping |
| Remove last | O(1) | Last position is known |
| Add at start | O(n) | Every index must shift by one |
| Insert in middle | O(n) | About n/2 shifts, constants dropped |
| Delete | O(n) | Items after it shift left |
| Search (unsorted) | O(n) | Check each item |

\*Dynamic arrays: see below.

**Static vs dynamic arrays**

- Static (C++ `int a[20]`): fixed size declared up front, because adjacent memory after it is not guaranteed free. Adding past the limit means copying to a bigger block by hand.
- Dynamic (Python lists, Java ArrayList): copy to a new, larger block automatically when full. Easier, but you give up control over memory (low-level languages like C++ can be faster because of that control).
- Why append is "O(1) mostly, sometimes O(n)": when the block is full, the array is copied into a new block (the course shows 4 to 8 slots, 7 to 14). That copy is O(n). Most appends are cheap, so the average (amortized) cost stays O(1).
- In interviews assume dynamic arrays and O(1) append; mention the occasional O(n) resize if asked.

**Implementing an array (not usually asked)**

- A class holding `length` and a `data` map from integer index to item is enough.
- `get(i)` returns `data[i]`. `append(item)` sets `data[length] = item` then adds 1 to `length`. `remove_last()` reads `data[length-1]`, deletes it, then subtracts 1 from `length`.
- `delete(index)`: save the item, shift everything after it left by one in a loop (`data[i] = data[i+1]`), then delete the last slot and subtract 1 from `length`. The loop is exactly why delete is O(n). Forgetting to delete the last slot leaves a stale duplicate.
- Lesson point: data structures are things you can build yourself, often on top of other structures.

**Strings are arrays of characters**

- Treat string questions as array questions: convert to an array of characters (or index with `s[i]`), loop or use a built-in, then join back to a string.

**Exercise 1: reverse a string**

- Check input first: not a string, missing, or length < 2 means nothing to do (return it).
- Version 1: loop `i` from `length-1` down to 0, append `s[i]` to a new array, then join it. O(n) time, O(n) space.
- Version 2: split into characters, reverse with the built-in, join.
- Interview point: many solutions are fine; explain trade-offs. Built-ins are shorter but know what they cost (O(n)).

**Exercise 2: merge two sorted arrays** (e.g. `[0,3,4,31]` + `[4,6,30]` gives `[0,3,4,4,6,30,31]`)

- Edge cases first: if one array is empty, return the other.
- Two-pointer idea: keep the current item and index of each array. While either has items, compare the two current items, append the smaller to `merged`, advance that array's pointer.
- Gotcha: one array runs out before the other, so check for that before comparing. Take from the first array if the second is used up, or if the first still has an item and it is smaller; otherwise take from the second.
- Complexity: O(a + b) time, O(a + b) space for the new array. (Not stated in the lesson. Sorting the concatenation would be O(n log n) and ignores the sorted input.)
- Interview points: test as you go, print values, and say out loud that you would extract `should_take_first_item`-style helper functions for readability even if you don't have time to code it.

**Arrays review: when to use**

- Good: fast lookups by index, fast adds and removes at the end, ordered, cache-friendly (items sit next to each other in memory), good for sorted data.
- Bad: slow inserts and deletes except at the end (shifting), static arrays have a fixed size.
- Arrays reappear later as the base for stacks and queues.

**Interview line:** "Arrays give O(1) index access and O(1) amortized append because items sit contiguously; inserting or deleting anywhere but the end is O(n) because the following items must shift. Dynamic arrays resize by copying into a bigger block, so a single append can be O(n) but the average is O(1). I treat strings as arrays of characters."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why is array access O(1)? | Start address plus index tells the computer exactly where the item is |
| Why is adding at the start O(n)? | Every existing item's index moves up by one |
| Why can append be O(n)? | A full dynamic array is copied into a bigger block; amortized it is O(1) |
| Static vs dynamic array? | Static has a fixed size set up front; dynamic resizes itself by copying |
| Reverse a string? | Convert to array, reverse (loop or built-in), join; O(n) |
| Merge two sorted arrays? | Two pointers, take the smaller each step; O(a+b) time and space |
| Why handle empty arrays first? | Returns early and avoids comparing missing items |
| When is an array a poor choice? | Frequent inserts or deletes at the front or middle |

**LeetCode after this topic:** [344. Reverse String](https://leetcode.com/problems/reverse-string/) (Easy; in place with two pointers, O(1) space), [88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) (Easy; merge into `nums1` from the back), and [1. Two Sum](https://leetcode.com/problems/two-sum/) if not done yet.

### Array patterns

A pattern is a reusable shape of solution. Find the clues in the question, then reach for the matching pattern.

#### How to identify the pattern

*Added beyond the course lessons.*

**Read the question for four things**

1. **What shape is the answer?** A contiguous stretch, a pair, one position, or a rearranged array.
2. **What do you know about the input?** Sorted or not, negative numbers or not.
3. **What are you allowed to spend?** "In place" or "O(1) extra space" rules out building a new array or hash map.
4. **What work does brute force repeat?** The pattern is whatever removes that repetition.

```mermaid
flowchart TD
    A[Array question] --> B{Contiguous subarray or substring?}
    B -->|Yes| C{What is asked?}
    C -->|Many range sums| P[Prefix sums]
    C -->|Count or find sum equal to k| H[Prefix sums + hash map]
    C -->|Longest, shortest or best| D{Does shrinking the window reliably fix it?}
    D -->|Yes| W[Sliding window]
    D -->|No, e.g. negatives with a sum rule| H
    B -->|No| E{Sorted, or can you sort it?}
    E -->|Find one value or boundary| BS[Binary search]
    E -->|Find a pair or triplet| T[Two pointers]
    E -->|Not sorted| F{Edit in place?}
    F -->|Yes| T
    F -->|No, need to look items up| M[Hash map]
```

The chart is a first guess, not a rule. Check it against a small example before coding.

| Clue words | What brute force repeats | Pattern |
| --- | --- | --- |
| "pair", "sorted", "reverse", "palindrome", "in place", "remove", "move" | Checking every pair, or shifting items again and again | Two pointers |
| "subarray", "substring", "consecutive", "of size k", "longest", "shortest", "at most" | Recomputing each stretch from scratch | Sliding window |
| "sum between index l and r", "many queries", "sum equals k", "pivot" | Adding up the same items again | Prefix sums |
| "sorted", "find", "first or last position", "insert position", "O(log n)" | Checking items that sorting already rules out | Binary search |

**The check that confirms each one**

| Pattern | Use it only if you can say |
| --- | --- |
| Two pointers | "After this comparison, I know which pointer to move and what I can safely skip" |
| Sliding window | "Growing moves the window one way (towards breaking the rule, or towards meeting it) and shrinking moves it back" |
| Prefix sums | "The array does not change between queries, and a range is one total minus another" |
| Binary search | "One look at the middle tells me which half cannot hold the answer" |

**Traps**

- Subarray and substring are contiguous. A **subsequence** can skip items, so a sliding window does not fit.
- Sorting loses the original indexes. If the question wants indexes of an unsorted array (Two Sum), use a hash map.
- Two pointers does not always need sorted input. In [11. Container With Most Water](https://leetcode.com/problems/container-with-most-water/) you move the shorter side, because keeping it can never give a bigger area.
- A large input (around 100,000 items) usually means O(n) or O(n log n) is expected, so nested loops are too slow.

**Practise identifying** (name the pattern before reading the right column)

| Question | Pattern and why |
| --- | --- |
| Largest sum of k consecutive numbers | Sliding window, fixed size |
| Shortest subarray with sum at least k, all positive | Sliding window, variable size |
| Count subarrays that sum to k, negatives allowed | Prefix sums + hash map: shrinking does not reliably lower the sum |
| Remove duplicates from a sorted array in place | Two pointers, read and write |
| Indexes of two numbers that add to a target, unsorted | Hash map: sorting would lose the indexes |
| First and last position of a value in a sorted array | Binary search, run once for each boundary |

**Say it in the interview:** "The input is sorted and I need a pair, so instead of checking every pair I can move two pointers inwards, which takes O(n) time and O(1) space."

#### The patterns

**1. Two pointers**

- Idea: keep two indexes and move them by a rule, instead of checking every pair.
- Opposite ends: start at both ends. For a pair with a target sum in a sorted array, move the left pointer up if the sum is too small and the right pointer down if it is too big.
- Example: `[1,3,4,6,8]`, target 10. 1+8=9 (move left), 3+8=11 (move right), 3+6=9 (move left), 4+6=10 (found).
- Same direction: a read pointer visits every item and a write pointer marks where the next kept item goes. Moving zeroes to the end turns `[0,1,0,3,12]` into `[1,3,12,0,0]`.
- Cost: O(n) time, O(1) extra space. Merging two sorted arrays (exercise 2 above) is also this pattern.
- Practice: [344. Reverse String](https://leetcode.com/problems/reverse-string/), [167. Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/), [283. Move Zeroes](https://leetcode.com/problems/move-zeroes/)

**2. Sliding window**

- Idea: keep a stretch of neighbouring items and update it as it moves, instead of recomputing each stretch.
- Fixed size k: add the item entering, subtract the item leaving. For `[2,1,5,1,3,2]` and k=3 the sums are 8, 7, 9, 6, so the best is 9.
- Variable size: move the right end to grow. While the window breaks the rule, move the left end to shrink. Record the best valid window.
- Example: longest substring without repeats in `abcabcbb` is `abc`, length 3.
- Cost: O(n), because each end only moves forward. A sum rule such as "at least k" needs non-negative numbers, otherwise shrinking does not reliably lower the sum.
- Practice: [643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/), [3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

**3. Prefix sums**

- Idea: precompute running totals once, then any range sum is one subtraction.
- `prefix[i]` is the sum of the first `i` items, so the sum from index `l` to `r` is `prefix[r+1] - prefix[l]`.
- Example: `[3,1,4,1,5]` gives prefix `[0,3,4,8,9,14]`. The sum of indexes 1 to 3 is 9 - 3 = 6.
- Cost: O(n) to build, O(1) per query, O(n) space.
- Practice: [303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/), [724. Find Pivot Index](https://leetcode.com/problems/find-pivot-index/)

**4. Binary search**

- Idea: look at the middle of a sorted range and throw away the half that cannot hold the answer.
- Keep `low` and `high`. While `low <= high`, check the middle. If it is too small set `low = mid + 1`, if too big set `high = mid - 1`.
- Example: find 9 in `[1,3,5,7,9,11]`. The middle is 5 (go right), then 9 (found).
- Cost: O(log n) time, O(1) space.
- Practice: [704. Binary Search](https://leetcode.com/problems/binary-search/), [35. Search Insert Position](https://leetcode.com/problems/search-insert-position/)

## 6. Hash tables

Source: 11 lessons (intro, hash function, collisions, in different languages, implement a hash table exercise and solution, `keys`, hash tables vs arrays, first recurring character exercise and solution, review). Lessons 008 and 012 had no transcript.

**What a hash table is**

- Key-value storage. Other names: hash map, map, unordered map, dictionary (Python), Map (Java), hash (Ruby).
- The key goes through a hash function, which gives an address (index) in memory where the key and value are stored together in a bucket. You pick the key, unlike array indexes 0, 1, 2.
- Used everywhere: databases, caches, and almost every coding interview along with arrays.

**Hash function**

- Takes any input and returns a fixed-length value. Properties: one way (you can't recover the input), deterministic (same input always gives the same output, called idempotent in the lesson), and a tiny input change gives a completely different output (MD5 of `hello` vs `Hello`).
- For a hash table, the hash is then mapped into the table's address range (modulo the size).
- Hash tables use a very fast built-in hash function and assume O(1). Slow ones like SHA-256 are for cryptography, where being slow is a feature.

**Big O**

| Operation | Average | Worst case |
| --- | --- | --- |
| Insert | O(1) | O(n) |
| Lookup | O(1) | O(n) |
| Delete | O(1) | O(n) |
| Search by key | O(1) | O(n) |
| Iterate all keys | O(n) over the whole memory space |  |

- No shifting of indexes like arrays, because there is no order.

**Collisions**

- Two different keys hash to the same address. Unavoidable: limited memory plus enough data.
- Separate chaining (shown in the course): the bucket holds a list of key-value pairs (a linked list, coming up in a later section); lookup scans the bucket.
- Other methods: open addressing and Robin Hood hashing.
- Many collisions make read/write O(n/k) where k is the table size. Dropping the constant gives O(n).
- In practice the language handles this, and it's rarely asked to implement, but you should be able to explain it.

**Different languages**

- Some built-in structures only allow string keys (other types are converted to strings). Others allow any type as the key.
- Some map types keep insertion order; plain hash tables have no guaranteed order.
- A set is like a map but stores only keys.

**Implementing a hash table (exercise)**

- Constructor takes a size and creates `self.data`, an array with `size` slots.
- `_hash(key)`: loop over the characters, `hash = (hash + char_code(key[i]) * i) % length(self.data)`.
- `set(key, value)`: `address = self._hash(key)`; if `self.data[address]` is empty, create an array there; then append `[key, value]`. Always appending handles collisions. Without that, a second key at the same address overwrote the first (shown live).
- `get(key)`: hash it, take the bucket at that address; if it exists, loop through the bucket and return the value for the pair whose key matches; otherwise nothing.
- `keys()`: loop over every slot in `self.data`, and for each non-empty slot collect the key. Cost is O(size of memory space), not O(number of keys). This is the main drawback versus arrays.
- Complexity: `set` O(1), `get` O(1) usually, O(n) if one bucket grows long (small table, bad hash).
- Slip in the lesson: `keys` takes `self.data[i][0][0]`, which returns only the first key in a bucket. With collisions, other keys in that bucket are missed. A correct version loops over every pair in the bucket.
- Slip in the lesson: `set` doesn't check whether the key already exists, so setting the same key twice adds a second pair (and `get` returns the first). Update in place if the key is found.

**Hash tables vs arrays**

- Hash tables: fast lookup by key, fast insert and delete, flexible keys. Weak at: no order, slow key iteration, extra memory, collisions.
- Arrays: ordered, items next to each other in memory, fast iteration; slow search by value and slow insert/delete in the middle.
- A hash table is like an array with a hash function that lets you choose the keys.

**Exercise: first recurring character** (`[2,5,1,2,3,5,1,2,4]` gives 2; `[2,1,1,2,3,5,1,2,4]` gives 1; all unique gives nothing)

- Brute force: nested loop, outer `i`, inner `j` starting at `i+1` (starting at 1 would compare an item to itself on later passes). Return `input[i]` on the first match. O(n^2) time, O(1) space.
- Hash version: one loop, check whether the item is already a key in the map; if yes return it, else add it. O(n) time, O(n) space. Same trade-off: spend memory to save time.
- Gotcha: store index `0` as the value and a check like `if map[item]` treats 0 as false. Check whether the key exists instead.
- The two versions can return different answers: for `[2,5,5,2,...]`, brute force returns 2 (the first element that ever repeats), hash returns 5 (the first element whose repeat appears earliest). Ask the interviewer which meaning they want. The lesson leaves the brute-force fix as a bonus challenge (track the earliest second occurrence).

**Review points**

- Pattern: hash maps usually turn O(n^2) nested loops into O(n), at the cost of O(n) extra space. Seen again in the common-item two arrays problem and later in dynamic programming.
- Interview heuristics: "hash map to improve time complexity" and "space-time trade-off".

**Interview line:** "A hash table hashes the key to an address, so insert, lookup and delete are O(1) on average. Collisions are handled by chaining or open addressing, and a badly overloaded table degrades to O(n). The trade-offs are no ordering, slow key iteration and extra memory. In interviews I reach for a hash map to replace a nested loop and get O(n) time with O(n) space."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why is hash table lookup O(1)? | The hash of the key gives the address directly, no scanning |
| What is a collision? | Two keys hash to the same address |
| How do you handle it? | Separate chaining (list per bucket), open addressing, Robin Hood hashing |
| When does lookup become O(n)? | Many keys in the same bucket (O(n/k) which simplifies to O(n)) |
| Why can't hash tables return keys in order? | Items sit at hashed addresses, not sequentially (some map types do keep insertion order) |
| Set vs Map? | Set stores only keys |
| Why is `keys()` slow in a hand-built table? | You scan every slot of the memory space, not just filled ones |
| Why not use SHA-256 for a hash table? | Too slow; it is designed for cryptography |
| What does a hash map trade for speed? | O(n) extra space |

**LeetCode after this topic:** [706. Design HashMap](https://leetcode.com/problems/design-hashmap/) (Easy; matches the build-your-own exercise), [387. First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/) (Easy; count with a map), and redo [1. Two Sum](https://leetcode.com/problems/two-sum/) with a hash map in O(n).

### Hash map patterns

The common thread: remember what you have seen so you do not have to search for it again.

| Clue in the question | Pattern |
| --- | --- |
| "Have I seen this?", duplicates, first repeat | Seen set |
| Find a pair that adds up to a target | Complement lookup |
| Counts, anagrams, most frequent | Frequency count |
| Put items that belong together in groups | Group by key |
| Count subarrays with a given sum | Prefix sums with a map |

**1. Seen set**

- Idea: walk the items once. If the current one is already in the set, you have your answer, otherwise add it.
- Example: `[2,5,1,2,3]`: the second 2 is already in the set, so 2 is the first recurring character.
- Cost: O(n) time, O(n) space, instead of O(n^2) with nested loops.
- Practice: [217. Contains Duplicate](https://leetcode.com/problems/contains-duplicate/)

**2. Complement lookup**

- Idea: for each number, the partner you need is `target - number`. Look it up, and if it is not there, store the current number with its index.
- Check before storing, so an item is not paired with itself.
- Example: `[2,7,11,15]`, target 9. Store 2 at index 0. At 7, the partner 2 is in the map, so the answer is indexes 0 and 1.
- Cost: O(n) time, O(n) space. Works on unsorted input, unlike two pointers.
- Practice: [1. Two Sum](https://leetcode.com/problems/two-sum/)

**3. Frequency count**

- Idea: map each item to how many times it appears, then read the counts.
- Example: `listen` and `silent` give the same letter counts, so they are anagrams.
- Cost: O(n) time, O(k) space for k distinct items.
- Practice: [242. Valid Anagram](https://leetcode.com/problems/valid-anagram/), [387. First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/)

**4. Group by key**

- Idea: work out a key that is identical for items in the same group, and append each item to the list under that key.
- Example: using the sorted letters as the key, `eat`, `tea` and `ate` all go under `aet`.
- Cost: O(n) lookups, plus the cost of building each key.
- Practice: [49. Group Anagrams](https://leetcode.com/problems/group-anagrams/)

**5. Prefix sums with a map**

- Idea: a subarray sums to k when the current running total minus an earlier running total equals k. Keep a map of how often each total has appeared.
- Start with `{0: 1}`. At each item, add it to the total, add the count stored for `total - k` to the answer, then record the total.
- Example: `[1,2,3]`, k=3 gives 2 subarrays: `[1,2]` and `[3]`.
- Cost: O(n) time, O(n) space. Handles negative numbers, unlike a sliding window.
- Practice: [560. Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/)
