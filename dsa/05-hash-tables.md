# Hash tables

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

## Hash map patterns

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

---

[Previous](./patterns/binary-search.md) · [Index](./README.md)
