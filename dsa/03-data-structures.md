# Data structures: the basics

Source: 5 lessons that open the data structures section (overview, what a data structure is, how computers store data, data structures in different languages, operations).

## Why data structures and algorithms

- A data structure is a collection of values (they can have relationships and functions applied to them). Algorithms are the steps that manipulate those values. Together they let you write programs.
- They are timeless: frameworks, libraries and syntax change, but every language, front end or game, sits on data structures and algorithms. That is why Facebook, Amazon, Netflix and Google ask about them.

## What a data structure is

- Think of containers: a backpack for books, drawers for clothes, a fridge for food. Each is specialised, and you would not store yogurt in a drawer. Likewise each data structure is specialised for what it does well.
- It is a way to organise data so it is easy to put in and take out. Programs model real life scenarios and data structures are how they organise that data.
- Arrays and hash tables are data structures. Blockchain is also just a data structure.
- There are many (the Wikipedia list is long), but only about five or six matter for interviews.
- Every one has trade offs (readability, memory, speed), which is why several exist.
- Two skills: **how to build one** and **how to use one**. Using them is more important, because they are usually pre built. The goal is picking the right structure for the problem (as with a hash table vs an array earlier).

## How computers store data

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

## Built in structures differ by language

- Each language has built in data types (for example numbers, strings and booleans) and data structures to organise them (for example arrays and hash maps). Other languages (for example Java) offer more built in, such as linked lists, stacks and priority queues.
- If a language lacks one, you can build it yourself (for example a stack).
- The course covers the roughly 90% of structures that interviews use. Each is marked on the course's roadmap diagram.

## Operations on data structures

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

## Quick Q&A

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

---

[Previous](./02-interviews.md) · [Index](./README.md) · [Next](./04-arrays.md)
