"""Simple callable latency benchmark."""
import statistics
import time

def benchmark(function, warmups=1, repetitions=5):
    if warmups < 0 or repetitions < 1: raise ValueError("Invalid iteration counts.")
    for _ in range(warmups): function()
    samples = []
    for _ in range(repetitions):
        start = time.perf_counter_ns(); function()
        samples.append((time.perf_counter_ns()-start)/1_000_000)
    return {"repetitions": repetitions, "mean_ms": statistics.fmean(samples),
            "median_ms": statistics.median(samples), "min_ms": min(samples), "max_ms": max(samples)}

def rank_benchmarks(results):
    ranked = []
    for name, result in results.items():
        if "median_ms" not in result or float(result["median_ms"]) < 0:
            raise ValueError(f"Invalid benchmark result: {name}")
        ranked.append((name, float(result["median_ms"])))
    return sorted(ranked, key=lambda row: (row[1], row[0]))
