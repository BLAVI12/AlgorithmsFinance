"""Check saved peer benchmark coverage and regenerate the report's table rows."""

from collections import defaultdict
import gzip
from itertools import product
import json
import math
from pathlib import Path
from statistics import median, stdev


ROOT = Path(__file__).resolve().parents[1]
SIZES = (10_000, 100_000)
SCENARIOS = ("buildup", "cancel_churn", "crowded", "mixed", "sweep")
SEEDS = (42, 43, 44)
VERSIONS = ("A", "B")
PEERS = ("joga", "jiaxin")
INPUTS = {
    f"stream__{scenario}__m{size}__seed{seed}__levels1000": (size, scenario, seed)
    for size, scenario, seed in product(SIZES, SCENARIOS, SEEDS)
}
RUNS = set(product(INPUTS, VERSIONS, range(5)))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def add_attempt(attempts, key, record):
    require(key in RUNS and key not in attempts, f"Unexpected or duplicate repeat: {key}")
    elapsed = record["elapsed_seconds"]
    size = INPUTS[key[0]][0]
    processed = record["events_processed"]
    stopped = record["stopped"]
    require(
        record["attempted"] is True and math.isfinite(elapsed) and elapsed > 0,
        f"Invalid elapsed time: {key}",
    )
    require(
        (stopped is True and 0 <= processed <= size and record.get("stop_reason"))
        or (stopped is False and processed == size),
        f"Invalid completion record: {key}",
    )
    attempts[key] = None if stopped else elapsed


def summarize(attempts):
    require(set(attempts) == RUNS, "Incomplete benchmark grid")
    groups = defaultdict(list)
    for (dataset_id, version, _repeat), elapsed in attempts.items():
        size, scenario, _seed = INPUTS[dataset_id]
        times = groups[size, scenario, version]
        if elapsed is not None:
            times.append(elapsed)

    cells = {}
    for key, times in groups.items():
        count = len(times)
        if count == 0:
            cells[key] = "Stopped (0/15)"
        else:
            sd = f"{stdev(times):.5f}" if count > 1 else "—"
            coverage = f" ({count}/15)" if count < 15 else ""
            cells[key] = f"{median(times):.5f} / {sd}{coverage}"
    return cells


def main():
    with gzip.open(ROOT / "results/raw_measurements.json.gz", "rt", encoding="utf-8") as file:
        archive = json.load(file)
    hashes = {
        row["dataset_id"]: row["event_sha256"] for row in archive["datasets"]
        if row["dataset_id"] in INPUTS
    }
    require(set(hashes) == set(INPUTS), "Archived input grid is incomplete")
    historical = {}
    for row in archive["records"]:
        dataset_id = row["dataset_id"]
        if (
            dataset_id in INPUTS
            and row["phase"] == "engine_replay"
            and row["measurement_kind"] == "timing"
        ):
            version = {"baseline": "A", "revised": "B"}[row["version"]]
            require(row["event_sha256"] == hashes[dataset_id], f"Archived hash mismatch: {dataset_id}")
            add_attempt(historical, (dataset_id, version, row["repeat"]), row)

    raw = json.loads((ROOT / "results/peer_benchmark_raw.json").read_text(encoding="utf-8"))
    require(set(raw) == set(PEERS), "Unexpected peers in the evidence")
    summaries = [summarize(historical)]
    for peer in PEERS:
        bundle = raw[peer]
        benchmark = bundle["benchmark"]
        protocol = benchmark["protocol"]
        require(
            benchmark["peer"] == peer
            and protocol["repeats"] == 5
            and protocol["per_repeat_time_limit_seconds"] == 5.0
            and protocol["warmup_events"] == 1_000,
            f"Unexpected benchmark protocol: {peer}",
        )
        attempts = {}
        for row in benchmark["timings"]:
            dataset_id = row["dataset_id"]
            require(
                row["event_sha256"] == hashes[dataset_id]
                and (row["event_count"], row["scenario"], row["seed"]) == INPUTS[dataset_id],
                f"Peer input mismatch: {peer} {dataset_id}",
            )
            for repeat in row["raw"]:
                add_attempt(attempts, (dataset_id, row["version"], repeat["repeat"]), repeat)
        checks = bundle["reference_correctness"]["checks"]
        require(
            len(checks) == len(INPUTS)
            and {check["dataset_id"] for check in checks} == set(INPUTS)
            and all(check["passed"] is True and check["events_checked"] == 1_000 for check in checks),
            f"Correctness evidence incomplete: {peer}",
        )
        summaries.append(summarize(attempts))

    expected = []
    for size, scenario in product(SIZES, SCENARIOS):
        cells = [summary[size, scenario, version] for summary in summaries for version in VERSIONS]
        expected.append(f"| {scenario} | " + " | ".join(cells) + " |")
    report = (ROOT / "PEER_BENCHMARK.md").read_text(encoding="utf-8")
    actual = [
        line for line in report.splitlines()
        if line.startswith(tuple(f"| {scenario} |" for scenario in SCENARIOS))
    ]
    require(expected == actual, "Report rows differ from the saved evidence")
    print("Verified 600 peer timing attempts, 60 correctness records, and all report medians and SDs.")


if __name__ == "__main__":
    main()
