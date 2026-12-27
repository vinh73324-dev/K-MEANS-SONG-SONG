"""Validate outputs of the full workflow: python tests/validate_pipeline_results.py [root]."""
import csv
import math
from collections import defaultdict
from pathlib import Path
import sys


def validate(root):
    specifications = {
        "kmeans_sweep_results.csv": (145, ["size_label", "mode", "threads", "init_method", "seed"]),
        "dot_results.csv": (105, ["size_label", "mode", "threads"]),
        "kmeans_init_results.csv": (200, ["size_label", "mode", "threads", "init_method", "seed"]),
    }
    threads = {"1", "2", "4", "8", "12", "16"}
    for filename, (expected_count, keys) in specifications.items():
        with (root / "results" / filename).open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == expected_count, (filename, len(rows))
        groups = defaultdict(list)
        comparisons = defaultdict(list)
        for row in rows:
            groups[tuple(row[key] for key in keys)].append(row)
            pair = (row["size_label"], row.get("init_method"), row.get("seed"))
            comparisons[pair].append(row)
            for field in ("io_time", "init_time", "compute_time", "total_time"):
                value = float(row[field])
                assert math.isfinite(value) and value >= 0, (filename, field)
            total = sum(float(row[field]) for field in ("io_time", "init_time", "compute_time"))
            assert math.isclose(total, float(row["total_time"]), abs_tol=2.1e-6)
        for key, values in groups.items():
            assert len(values) == 5 and {r["run_id"] for r in values} == {"1", "2", "3", "4", "5"}, key
        for pair, values in comparisons.items():
            seq = [r for r in values if r["mode"] == "sequential"]
            assert len(seq) == 5 and {r["threads"] for r in seq} == {"1"}, pair
            parallel = [r for r in values if r["mode"] == "parallel"]
            expected = {"16"} if filename == "kmeans_init_results.csv" or pair[0].startswith(("d_", "k_")) else threads
            assert {r["threads"] for r in parallel} == expected, pair
            field = "dot_result" if filename == "dot_results.csv" else "sse"
            reference = float(seq[0][field])
            assert all(math.isclose(float(r[field]), reference, rel_tol=1e-7, abs_tol=1e-4) for r in values), pair
            if field == "sse":
                assert len({r["iterations"] for r in values}) == 1, pair
        if filename == "kmeans_init_results.csv":
            assert {r["init_method"] for r in rows} == {"random", "kmeans++"}
            assert {int(r["seed"]) for r in rows} == set(range(17, 27))
        if filename == "kmeans_sweep_results.csv":
            assert {r["init_method"] for r in rows} == {"random"}
            assert {r["seed"] for r in rows} == {"17"}
        print(f"Đạt: {filename}, {len(rows)} lượt đo, {len(groups)} cấu hình")
    for name in ("kmeans_speedup.png", "kmeans_efficiency.png", "kmeans_time_breakdown.png",
                 "kmeans_ndk.png", "clusters_blobs_d_2.png", "dot_product_speedup_efficiency.png"):
        assert (root / "plots" / name).stat().st_size > 0, name
    for name in ("summary_kmeans_metrics.csv", "summary_dot_metrics.csv",
                 "summary_kmeans_init.csv", "tong_ket.md"):
        assert (root / "results" / name).stat().st_size > 0, name
    print("Đạt: Đã có đầy đủ biểu đồ và tệp tổng hợp")


if __name__ == "__main__":
    validate(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
