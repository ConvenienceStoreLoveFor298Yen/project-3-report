import time, heapq, random, gc
from collections import deque

def timed(func, n):
    gc.collect()
    start = time.perf_counter()
    func(n)
    return time.perf_counter() - start

def run_list(n):
    q = []
    for i in range(n):
        q.append(i)
    while q:
        q.pop(0)

def run_deque(n):
    q = deque()
    for i in range(n):
        q.append(i)
    while q:
        q.popleft()

def run_heap(n):
    h = []
    r = random.random
    for i in range(n):
        heapq.heappush(h, (r(), i))
    while h:
        heapq.heappop(h)

for n in [250_000, 500_000]:
    print("list", n, round(timed(run_list, n), 2), flush=True)
for n in [1_000_000, 10_000_000, 50_000_000, 100_000_000]:
    print("deque", n, round(timed(run_deque, n), 2), flush=True)
for n in [1_000_000, 5_000_000, 20_000_000]:
    print("heap", n, round(timed(run_heap, n), 2), flush=True)
