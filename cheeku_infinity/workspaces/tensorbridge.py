"""Bounded callable latency benchmark and deterministic result ranking."""
import math
import statistics
import time

MAX_WARMUPS = 1_000
MAX_REPETITIONS = 10_000


def benchmark(function, warmups=1, repetitions=5):
    if not callable(function):
        raise TypeError("function must be callable.")
    if not isinstance(warmups, int) or isinstance(warmups, bool) or not 0 <= warmups <= MAX_WARMUPS:
        raise ValueError(f"warmups must be between 0 and {MAX_WARMUPS}.")
    if not isinstance(repetitions, int) or isinstance(repetitions, bool) or not 1 <= repetitions <= MAX_REPETITIONS:
        raise ValueError(f"repetitions must be between 1 and {MAX_REPETITIONS}.")
    for _ in range(warmups):
        function()
    samples = []
    for _ in range(repetitions):
        start = time.perf_counter_ns()
        function()
        samples.append((time.perf_counter_ns() - start) / 1_000_000)
    return {
        "repetitions": repetitions,
        "mean_ms": statistics.fmean(samples),
        "median_ms": statistics.median(samples),
        "min_ms": min(samples),
        "max_ms": max(samples),
    }


def rank_benchmarks(results):
    if not isinstance(results, dict):
        raise TypeError("results must be a mapping.")
    ranked = []
    for name, result in results.items():
        if not isinstance(name, str) or not isinstance(result, dict) or "median_ms" not in result:
            raise ValueError("Every benchmark result needs a name and median_ms.")
        try:
            median = float(result["median_ms"])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid median latency for {name}.") from exc
        if not math.isfinite(median) or median < 0:
            raise ValueError(f"Invalid median latency for {name}.")
        ranked.append((name, median))
    return sorted(ranked, key=lambda row: (row[1], row[0]))
