"""
Project 3: Scalability and Performance Report
Compares three queue approaches:
  1. list used as a queue (append, pop(0))
  2. collections.deque (append, popleft)
  3. heapq priority queue (heappush, heappop)

Part 1 tests the raw queue operations.
Part 2 tests BFS on graphs that get bigger, using each queue.

Run:  python queue_performance_study.py
Makes: results_raw_queue.csv, results_bfs.csv, performance_chart.png
"""

import csv
import heapq
import random
import statistics
import time
from collections import deque

REPEATS = 7          # run each test several times, then use the median
SEED = 42


# ---------------------------------------------------------------------------
# Part 1: raw queue operations (add n items, then remove all n items)
# ---------------------------------------------------------------------------

def run_list_queue(n):
    queue = []
    for i in range(n):
        queue.append(i)
    while queue:
        queue.pop(0)          # O(n): every item behind it shifts left


def run_deque_queue(n):
    queue = deque()
    for i in range(n):
        queue.append(i)
    while queue:
        queue.popleft()       # O(1)


def run_priority_queue(n, priorities):
    heap = []
    for i in range(n):
        heapq.heappush(heap, (priorities[i], i))   # O(log n)
    while heap:
        heapq.heappop(heap)                        # O(log n)


# ---------------------------------------------------------------------------
# Part 2: BFS with each queue type
# All three return the same visit order, so the comparison is fair.
# ---------------------------------------------------------------------------

def bfs_list(start, graph):
    """BEFORE the refactor: list as a queue."""
    queue = [start]
    visited = {start}
    order = []
    while queue:
        current = queue.pop(0)
        order.append(current)
        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def bfs_deque(start, graph):
    """AFTER the refactor: deque as a queue."""
    queue = deque([start])
    visited = {start}
    order = []
    while queue:
        current = queue.popleft()
        order.append(current)
        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def bfs_priority_queue(start, graph):
    """Priority queue version. Priority is (level, counter) so the order
    matches BFS. This is the same shape as Dijkstra with all weights = 1."""
    heap = [(0, 0, start)]
    visited = {start}
    order = []
    counter = 1               # breaks ties so nodes come out in arrival order
    while heap:
        level, _, current = heapq.heappop(heap)
        order.append(current)
        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                heapq.heappush(heap, (level + 1, counter, neighbor))
                counter += 1
    return order


def make_graph(num_nodes, avg_degree, rng):
    """Random connected undirected graph stored as an adjacency list."""
    graph = {i: set() for i in range(num_nodes)}
    # a random chain first, so every node is reachable
    nodes = list(range(num_nodes))
    rng.shuffle(nodes)
    for a, b in zip(nodes, nodes[1:]):
        graph[a].add(b)
        graph[b].add(a)
    # then extra random edges until we reach the average degree
    extra = (num_nodes * avg_degree) // 2 - (num_nodes - 1)
    for _ in range(max(extra, 0)):
        a, b = rng.randrange(num_nodes), rng.randrange(num_nodes)
        if a != b:
            graph[a].add(b)
            graph[b].add(a)
    return {k: list(v) for k, v in graph.items()}


# ---------------------------------------------------------------------------
# Timing helper
# ---------------------------------------------------------------------------

def median_time(func, *args):
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        func(*args)
        times.append(time.perf_counter() - start)
    return statistics.median(times), min(times), max(times)


def main():
    rng = random.Random(SEED)

    # ---------------- Part 1 ----------------
    raw_sizes = [1_000, 2_000, 4_000, 8_000, 16_000, 32_000, 64_000, 128_000]
    raw_rows = []
    print("PART 1: raw queue operations (median seconds, 7 runs)")
    print(f"{'n':>8} {'list':>10} {'deque':>10} {'heapq':>10}")
    for n in raw_sizes:
        priorities = [rng.random() for _ in range(n)]
        t_list = median_time(run_list_queue, n)[0]
        t_deque = median_time(run_deque_queue, n)[0]
        t_heap = median_time(run_priority_queue, n, priorities)[0]
        raw_rows.append((n, t_list, t_deque, t_heap))
        print(f"{n:>8} {t_list:>10.5f} {t_deque:>10.5f} {t_heap:>10.5f}")

    with open("results_raw_queue.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "list_seconds", "deque_seconds", "heapq_seconds"])
        w.writerows(raw_rows)

    # ---------------- Part 2 ----------------
    graph_sizes = [1_000, 2_000, 4_000, 8_000, 16_000, 32_000, 64_000, 128_000]
    bfs_rows = []
    print("\nPART 2: BFS on random graphs, average degree 4 (median seconds)")
    print(f"{'V':>8} {'E':>9} {'list':>10} {'deque':>10} {'heapq':>10}")
    for v in graph_sizes:
        graph = make_graph(v, 4, rng)
        edges = sum(len(n) for n in graph.values()) // 2

        # correctness check: all three must visit the same nodes in the same order
        a, b, c = bfs_list(0, graph), bfs_deque(0, graph), bfs_priority_queue(0, graph)
        assert a == b == c, "BFS versions disagree"
        assert len(a) == v, "graph was not fully connected"

        t_list = median_time(bfs_list, 0, graph)[0]
        t_deque = median_time(bfs_deque, 0, graph)[0]
        t_heap = median_time(bfs_priority_queue, 0, graph)[0]
        bfs_rows.append((v, edges, t_list, t_deque, t_heap))
        print(f"{v:>8} {edges:>9} {t_list:>10.5f} {t_deque:>10.5f} {t_heap:>10.5f}")

    with open("results_bfs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["V", "E", "list_seconds", "deque_seconds", "heapq_seconds"])
        w.writerows(bfs_rows)

    # growth ratios: how much does time grow when input doubles?
    print("\nDOUBLING RATIOS (time at 2n / time at n). O(n)~2.0, O(n log n)~2.1, O(n^2)~4.0")
    for name, rows, cols in (("raw", raw_rows, (1, 2, 3)), ("bfs", bfs_rows, (2, 3, 4))):
        for label, col in zip(("list", "deque", "heapq"), cols):
            ratios = [rows[i + 1][col] / rows[i][col] for i in range(len(rows) - 1)]
            print(f"  {name:>3} {label:>5}: avg last 4 ratios = {statistics.mean(ratios[-4:]):.2f}")

    # ---------------- Chart ----------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
        xs = [r[0] for r in raw_rows]
        axes[0].plot(xs, [r[1] for r in raw_rows], "o-", label="list.pop(0)")
        axes[0].plot(xs, [r[2] for r in raw_rows], "s-", label="deque.popleft()")
        axes[0].plot(xs, [r[3] for r in raw_rows], "^-", label="heapq (priority queue)")
        axes[0].set_title("Part 1: add n items, remove n items")
        axes[0].set_xlabel("n (items)")
        axes[1].plot([r[0] for r in bfs_rows], [r[2] for r in bfs_rows], "o-", label="BFS with list")
        axes[1].plot([r[0] for r in bfs_rows], [r[3] for r in bfs_rows], "s-", label="BFS with deque")
        axes[1].plot([r[0] for r in bfs_rows], [r[4] for r in bfs_rows], "^-", label="BFS with heapq")
        axes[1].set_title("Part 2: BFS on random graphs (avg degree 4)")
        axes[1].set_xlabel("V (nodes)")
        for ax in axes:
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_ylabel("median time (seconds, log scale)")
            ax.grid(True, which="both", alpha=0.3)
            ax.legend()
        fig.tight_layout()
        fig.savefig("performance_chart.png", dpi=150)
        print("\nSaved performance_chart.png")
    except ImportError:
        print("\nmatplotlib not installed, skipped chart")


if __name__ == "__main__":
    main()
