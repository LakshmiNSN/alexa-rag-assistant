
import statistics
import time

from semantic_search import semantic_search

times = []

for _ in range(21):
    start = time.perf_counter()
    semantic_search("What does RAG stand for?")
    times.append((time.perf_counter() - start) * 1000)

print(f"First request: {times[0]:.1f} ms")
print(f"Median of next 20: {statistics.median(times[1:]):.1f} ms")
