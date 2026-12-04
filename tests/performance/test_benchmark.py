import csv
import json

from voxguard.evaluation.benchmark import run_benchmarks


def test_metrics_export_and_real_acknowledgements(tmp_path):
    report = run_benchmarks(tmp_path, calls=4, repeats=1, workers=2, seed=57)
    rows = report["runs"]
    assert [r["mode"] for r in rows] == ["keyword", "sequential", "streaming", "hybrid"]
    assert len({r["events"] for r in rows}) == 1
    for row in rows:
        assert row["seconds"] > 0 and row["calls"] == 4
        assert row["events_per_second"] == row["events"] / row["seconds"]
        assert 0 <= row["latency_ms"]["p50"] <= row["latency_ms"]["p99"]
        if row["queue"]:
            assert row["queue"]["completed"] == row["persistence"]["total_calls"] == 4
    assert json.loads((tmp_path/"latest.json").read_text(encoding="utf-8"))["runs"] == rows
    with (tmp_path/"latest.csv").open(encoding="utf-8") as stream:
        assert len(list(csv.DictReader(stream))) == len(rows)
