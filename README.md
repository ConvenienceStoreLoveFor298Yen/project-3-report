# Project 3: Scalability and Performance Report

## What I Compared

I compared three ways to store items that are waiting their turn. The first is a Python list used as a queue, where I add with `append` and remove from the front with `pop(0)`. The second is a `deque` from the collections module, where I add with `append` and remove with `popleft`. The third is a priority queue made with `heapq`, which is a min-heap like the one in Lab 9.

I picked these because they all hold items in line, but they work differently inside. The list is the simple queue from Lesson 5, the deque is the better approach, and the heap is the structure from Lab 9.

I tested them two ways. First, I added n items and then removed all of them. Second, I ran BFS on graphs that kept getting bigger, using each queue. All three BFS versions give the same visit order, so the comparison is fair.

The question I wanted to answer is whether the queue I pick changes how well BFS handles bigger graphs, and whether a priority queue is worth using when I only need first in, first out.

## Expected Big O

| Approach | Add | Remove | n adds and n removes | BFS total |
| --- | --- | --- | --- | --- |
| List queue | O(1) | O(n) | O(n²) | O(V² + E) |
| Deque queue | O(1) | O(1) | O(n) | O(V + E) |
| Priority queue (heap) | O(log n) | O(log n) | O(n log n) | O((V + E) log V) |

The list is slow because `pop(0)` has to shift every other item to the left. That makes each remove O(n), so removing n items is O(n²). This is the same reason the queue was slow and the stack was not in Lesson 5.

The deque moves its front spot instead of shifting items, so adding and removing are both O(1). Doing it n times is O(n).

The heap has to bubble up or bubble down on every add and remove, and that takes O(log n). Doing it n times is O(n log n).

In BFS, every node is added and removed once, and every edge is checked once. With the deque that gives O(V + E). With the list, the removes make it O(V²). BFS does not need priorities, so I expect the heap to be slower than the deque. Space is O(n) for all three.

## How I Tested

I tested sizes from 1,000 up to 128,000, doubling each time. For BFS I made random graphs with about 4 connections per node. I used a fixed seed (42) so I can get the same graphs again.

I timed everything with `time.perf_counter()`. I ran each test 7 times and used the middle time, so one slow run would not change the results. Before timing each graph, the code checks that all three BFS versions visit the nodes in the same order.

To check growth, I divided each time by the time at half the size. A result near 2 means O(n), a little above 2 means O(n log n), and near 4 means O(n²).

## Results

All times are in seconds.

![Performance chart](performance_chart.png)

**Part 1: add n items, then remove n items**

| n | List | Deque | Heap |
| --- | --- | --- | --- |
| 1,000 | 0.00009 | 0.00005 | 0.00045 |
| 2,000 | 0.00024 | 0.00011 | 0.00094 |
| 4,000 | 0.00072 | 0.00025 | 0.00129 |
| 8,000 | 0.00309 | 0.00032 | 0.00494 |
| 16,000 | 0.01740 | 0.00064 | 0.00819 |
| 32,000 | 0.07350 | 0.00119 | 0.01991 |
| 64,000 | 0.29843 | 0.00239 | 0.05475 |
| 128,000 | 1.19405 | 0.00509 | 0.14889 |

**Part 2: BFS on random graphs**

| V (nodes) | E (edges) | List | Deque | Heap |
| --- | --- | --- | --- | --- |
| 1,000 | 1,995 | 0.00022 | 0.00020 | 0.00042 |
| 2,000 | 3,998 | 0.00045 | 0.00041 | 0.00086 |
| 4,000 | 7,992 | 0.00108 | 0.00084 | 0.00207 |
| 8,000 | 15,998 | 0.00363 | 0.00278 | 0.00562 |
| 16,000 | 31,998 | 0.01252 | 0.00729 | 0.01532 |
| 32,000 | 63,996 | 0.05889 | 0.02449 | 0.04972 |
| 64,000 | 127,999 | 0.22940 | 0.05343 | 0.09752 |
| 128,000 | 255,995 | 0.82553 | 0.20585 | 0.28580 |

**How much the time grew each time the size doubled** (average of the last 4 doublings)

| Test | List | Deque | Heap |
| --- | --- | --- | --- |
| Part 1: add and remove | 4.48 | 2.01 | 2.39 |
| Part 2: BFS | 3.91 | 3.00 | 2.72 |
| What I expected | about 4 | about 2 | a little above 2 |

## What the Results Mean

The deque scaled the best. At 128,000 items it took 0.005 seconds, while the list took 1.19 seconds. That makes the list about 230 times slower.

Part 1 matched my Big O guesses. The list grew by about 4 each time the size doubled, which fits O(n²). The deque grew by about 2, which fits O(n). The heap was a little above 2, which fits O(n log n).

Part 2 did not match as cleanly. The list was still close to 4, so it still grows like O(n²). The deque grew by 3, which is more than the 2 I expected from O(V + E). This is likely because the graph, the visited set, and the order list all get bigger, so memory starts to matter.

At 1,000 nodes the list and the deque were almost the same in BFS (0.00022 and 0.00020 seconds). The list only gets bad when the graph gets bigger, so a small test would have hidden the problem.

The list is the easiest to write but gets very slow as the queue grows. The deque is just as easy to write and was the fastest at large sizes. The heap is slower because of the log n work, and it needs a counter to keep the first in, first out order. What it gives in return is the ability to handle priorities, which the deque cannot do.

A priority queue is good when the priorities stay the same. If a priority needs to change, I have to loop through every item to find it, which is O(n), and then fix the heap. A plain queue is too basic for this because it only knows the order items were added and has no priorities at all.

## Recommendation

I would use a deque for BFS and for any normal queue. It was the fastest at large sizes and the code is just as simple.

I would only use the heap when the items have different priorities, like the tasks in Lab 9, and when those priorities do not change often. If a priority has to change, finding the task is O(n), so a heap is not great for that. BFS does not need priorities, so the heap would just add extra work.

I would avoid `pop(0)` on a list when the queue could get big. At 128,000 nodes, BFS with the list took 0.826 seconds and BFS with the deque took 0.206 seconds, which is about 4 times slower.

## One Improvement I Made

The results showed the list version of BFS was slowest as the graph grew, so I changed the queue from a list to a deque.

```python
# Before
queue = [start]
current = queue.pop(0)

# After
queue = deque([start])
current = queue.popleft()
```

The output stayed the same, and the code checks that with an assert. BFS at 128,000 nodes went from 0.826 seconds to 0.206 seconds.

## Large Input Size Tests

I wanted to see what happens at much bigger sizes. One billion items was not possible in Python, because the deque alone would need about 36 GB of memory and my computer has 7 GB. So I ran the biggest sizes it could hold. These tests only add and remove items, so BFS was not included.

| Queue | Size | Time (seconds) |
| --- | --- | --- |
| List | 250,000 | 5.30 |
| List | 500,000 | 32.66 |
| Deque | 1,000,000 | 0.07 |
| Deque | 10,000,000 | 0.60 |
| Deque | 50,000,000 | 2.82 |
| Deque | 100,000,000 | 5.39 |
| Heap | 1,000,000 | 2.79 |
| Heap | 5,000,000 | 19.41 |

The heap test at 20,000,000 did not finish, most likely because the computer ran out of memory.

The deque kept growing in a straight line. Going from 10 million to 100 million took 0.60 seconds to 5.39 seconds, which is about 9 times for 10 times the size. That matches O(n). The list matched O(n²) again, and at only 500,000 items it already took 32 seconds. The heap was slower than I predicted from the small tests (19.41 seconds at 5 million instead of about 8). I think a big heap jumps around in memory more, but I did not test that.

Using these results, I predict what 1 billion items would take. These are only my best predictions.

| Queue | Predicted time at 1 billion | Memory needed |
| --- | --- | --- |
| List | about 2 years or more | about 36 GB |
| Deque | about 1 minute | about 36 GB |
| Heap | more than 30 minutes | over 100 GB |

Those were the basic queue tests. I also tried 100 million records in a database, using SQLite as a small stand in for Postgres. Each row is a task with an id and a priority, like in Lab 9.

| Rows | No index: next task (seconds) | With index: next task (ms) | With index: change a priority (ms) |
| --- | --- | --- | --- |
| 100,000 | 0.0037 | 0.003 | 0.001 |
| 1,000,000 | 0.0346 | 0.003 | 0.001 |
| 10,000,000 | 0.4266 | 0.003 | 0.001 |
| 100,000,000 | 3.4944 | 0.004 | 0.002 |

Without the index, the database looks at every row, so the time grows with the rows, which is O(n). With the index it barely moved, which is O(log n). At 100 million rows the index was about 870,000 times faster.

The index is like a priority queue that I can also search. It is a B-tree, which keeps every row sorted, so it finds the next task or any one task in O(log n). A heap only keeps the smallest item on top, so finding one task means looping through everything, which is O(n).

## Limitations

- Removing from the front of a list is O(n) because every other item has to shift over, while a deque is O(1) because it just moves a pointer.
- The times change a little each run and depend on my computer, so the numbers will be different on another one.
- The main BFS tests stopped at 128,000. The bigger runs only tested the queues by themselves, not BFS.
- I only used one kind of random graph. Graphs with many more connections, or long thin ones, could act differently.
- The deque BFS grew a little more than expected, which is likely from memory use.
- The heap BFS stores extra data (the level and a counter), so it does more work per item than the other two.

## Files

- [queue_performance_study.py](queue_performance_study.py): the main tests (Part 1 and Part 2 BFS)
- [big_run.py](big_run.py): the large input size tests
- [api_exercise.py](api_exercise.py): the SQLite test (needs about 2.5 GB of free disk space for the 100 million row run)
- [results_raw_queue.csv](results_raw_queue.csv): saved times for Part 1
- [results_bfs.csv](results_bfs.csv): saved times for Part 2
- [performance_chart.png](performance_chart.png): the chart
