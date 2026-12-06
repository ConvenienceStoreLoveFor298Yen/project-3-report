"""
Final exercise: a tiny task "backend" on a real database (SQLite).
Same idea as Lab 9, but the tasks live in a table instead of a Python list.
Sizes go up to 100 million rows.
Compares:
  A. next task with NO index   (scans every row, like looping a list)
  B. next task WITH an index   (B-tree, like a heap you never rebuild)
  C. complete next task (delete the top one) WITH the index
  D. change one task's priority by id WITH the index
"""
import os, sqlite3, statistics, time

def median_time(func, repeats):
    times = []
    for _ in range(repeats):
        s = time.perf_counter(); func(); times.append(time.perf_counter() - s)
    return statistics.median(times)

def run(n):
    path = f"tasks_{n}.db"
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=OFF"); db.execute("PRAGMA synchronous=OFF")
    db.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, priority INTEGER)")

    t = time.perf_counter()
    db.execute(f"""WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c WHERE x<{n})
                   INSERT INTO tasks(priority) SELECT abs(random())%1000+1 FROM c""")
    db.commit()
    t_insert = time.perf_counter() - t

    nxt = "SELECT id, priority FROM tasks ORDER BY priority, id LIMIT 1"
    reps_scan = 3 if n <= 10_000_000 else 1
    t_scan = median_time(lambda: db.execute(nxt).fetchone(), reps_scan)

    t = time.perf_counter()
    db.execute("CREATE INDEX idx_priority ON tasks(priority)")
    db.commit()
    t_index_build = time.perf_counter() - t

    t_next = median_time(lambda: db.execute(nxt).fetchone(), 20)
    t_done = median_time(lambda: db.execute(
        "DELETE FROM tasks WHERE id = (SELECT id FROM tasks ORDER BY priority, id LIMIT 1)"), 20)
    t_change = median_time(lambda: db.execute(
        "UPDATE tasks SET priority = 1 WHERE id = ?", (n // 2,)), 20)
    size_mb = os.path.getsize(path) / 1e6
    db.close(); os.remove(path)
    print(f"{n:>11,} | insert {t_insert:7.1f}s | A scan {t_scan:8.4f}s | index build {t_index_build:7.1f}s | "
          f"B next {t_next*1000:7.3f}ms | C done {t_done*1000:7.3f}ms | D change {t_change*1000:7.3f}ms | {size_mb:,.0f} MB", flush=True)

for n in [100_000, 1_000_000, 10_000_000, 100_000_000]:
    run(n)
