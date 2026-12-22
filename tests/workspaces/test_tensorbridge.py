import pytest
from cheeku_infinity.workspaces.tensorbridge import benchmark, rank_benchmarks

def test_benchmark_and_rank():
    result = benchmark(lambda: sum(range(20)), warmups=1, repetitions=3)
    assert result["repetitions"] == 3 and result["min_ms"] <= result["max_ms"]
    assert rank_benchmarks({"slow":{"median_ms":2},"fast":{"median_ms":1}})[0][0] == "fast"

def test_benchmark_rejects_invalid_counts_and_results():
    with pytest.raises(ValueError):
        benchmark(lambda:None,repetitions=0)
    with pytest.raises(ValueError):
        benchmark(lambda:None,warmups=-1)
    with pytest.raises(ValueError):
        rank_benchmarks({"bad":{"median_ms":-1}})
