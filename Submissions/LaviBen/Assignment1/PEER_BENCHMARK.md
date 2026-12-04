# Assignment 1 peer order book benchmark

This benchmark replayed versions A and B from Joga Singh and Jiaxin Huang on the same 30 synthetic streams used in Ben Lavi’s archived Assignment 1 benchmark. Each peer B engine completed all 150 repeats across the two sizes. At 100,000 events, both peer A versions reached the five-second cap on every workload except cancel churn. Both peers’ A and B versions matched Ben’s revised engine throughout the checked prefixes.

## Results

Each cell gives **median / sample SD**, in seconds per replay. The median and SD pool completed repeats across seeds 42–44. Each cell has 15 attempts, and completion counts appear wherever fewer than 15 finished. Sample SD uses the arithmetic mean and denominator `n − 1`. It reflects variation across seeds and repeats. Timeouts are excluded from both statistics, so partial rows summarize only runs that finished. Jiaxin’s 10k sweep A SD uses just two observations.

### 10,000 events

| Workload | Ben A | Ben B | Joga A | Joga B | Jiaxin A | Jiaxin B |
|---|---:|---:|---:|---:|---:|---:|
| buildup | 2.62286 / 0.06136 | 0.01806 / 0.00025 | 4.13493 / 0.16724 (14/15) | 0.02148 / 0.00104 | 3.90641 / 0.03300 | 0.01524 / 0.00031 |
| cancel_churn | 0.01155 / 0.00011 | 0.01290 / 0.00011 | 0.01571 / 0.00013 | 0.01683 / 0.00509 | 0.00913 / 0.00009 | 0.01269 / 0.00009 |
| crowded | 2.60244 / 0.19315 | 0.01713 / 0.00038 | 4.19041 / 0.07971 | 0.02066 / 0.00160 | 4.49431 / 0.26763 (9/15) | 0.01669 / 0.00484 |
| mixed | 0.39767 / 0.01613 | 0.01671 / 0.00008 | 0.64171 / 0.08450 | 0.02204 / 0.00214 | 0.58738 / 0.03515 | 0.01656 / 0.00498 |
| sweep | 3.53806 / 0.05959 | 0.01940 / 0.00024 | 4.22240 / 0.05681 (13/15) | 0.02377 / 0.00061 | 4.98017 / 0.02236 (2/15) | 0.01917 / 0.01376 |

### 100,000 events

| Workload | Ben A | Ben B | Joga A | Joga B | Jiaxin A | Jiaxin B |
|---|---:|---:|---:|---:|---:|---:|
| buildup | Stopped (0/15) | 0.20844 / 0.03243 | Stopped (0/15) | 0.28259 / 0.03715 | Stopped (0/15) | 0.20938 / 0.03407 |
| cancel_churn | 0.11512 / 0.00340 | 0.12831 / 0.00106 | 0.15694 / 0.00147 | 0.16840 / 0.00660 | 0.09190 / 0.02089 | 0.12902 / 0.00724 |
| crowded | Stopped (0/15) | 0.20436 / 0.03862 | Stopped (0/15) | 0.31226 / 0.24018 | Stopped (0/15) | 0.21107 / 0.08012 |
| mixed | Stopped (0/15) | 0.16736 / 0.00153 | Stopped (0/15) | 0.21757 / 0.02362 | Stopped (0/15) | 0.16982 / 0.01845 |
| sweep | Stopped (0/15) | 0.21563 / 0.02463 | Stopped (0/15) | 0.29080 / 0.11081 | Stopped (0/15) | 0.23460 / 0.12028 |

Jiaxin B had the lower pooled median of the two peers in all ten workload and size combinations. Ben B had the lower archived median on all five 100k workloads. Ben’s timings come from an earlier session, and small differences such as the 100k buildup gap do not establish a stable speed ranking. Joga’s 100k crowded B showed the largest observed SD among B rows. Cancel churn favored A over B for all three submissions at both sizes, consistent with the lower overhead of scanning a small active book.

## Retry results through 3 December 2026 at 16:50 CET

The follow-up replays use the same streams and repeat identities, with a
15-second cap at 10k and a 60-second cap at 100k. This snapshot records 25 of
202 retry outcomes. All 22 retries at 10k finished. At 100k, Ben's first two
mixed A retries finished and a third hit the cap after 97,366 events. The
other 177 retries were pending at the snapshot cutoff.

The follow-up comparison retains completed five-second runs and substitutes
the recorded retry outcome for each original timeout. For each workload and
version, it reports the median and sample SD of completed replays, with
separate completed, stopped, and pending counts. The original five-second
results are shown above.

| Events | Workload | Submission | Version | Median (s) | Sample SD (s) | Completed / stopped / pending |
|---:|---|---|---|---:|---:|---:|
| 10,000 | Buildup | Joga | A | 4.12576 | 0.17951 | 15 / 0 / 0 |
| 10,000 | Crowded | Jiaxin | A | 4.37278 | 0.24350 | 15 / 0 / 0 |
| 10,000 | Sweep | Joga | A | 4.22595 | 0.09849 | 15 / 0 / 0 |
| 10,000 | Sweep | Jiaxin | A | 4.81527 | 0.20577 | 15 / 0 / 0 |
| 100,000 | Mixed | Ben | A | 52.92611 | 5.23016 | 2 / 1 / 12 |

[Full comparison at both sizes](results/peer_benchmark_retry_comparison.txt) ·
[Raw retry outcomes](results/peer_benchmark_retry_repeats.jsonl)

## Inputs and measurement

- Five standard stream workloads, two event counts, three seeds, and 1,000 available price levels. All 30 peer input hashes match the corresponding Ben archive entries. The data are synthetic. Queue concentration and separate liquidation experiments fall outside this comparison.
- A is the baseline and B is the revision. Joga A scans and sorts eligible makers and Joga B uses price heaps, FIFO price queues, and an active-order index. Jiaxin A scans for the best maker and Jiaxin B uses price heaps, deques, and an active-order index with lazy cancellation and compaction.
- Input generation, reading, and verification finished before the replay clock started. Each engine warmed up on the first 1,000 events and then attempted five full replays per stream with a fresh book each time. The `time.perf_counter` clock covered book construction and event dispatch, including returned results. The final result stayed alive through the clock read. The 5 s cap applied to each repeat. Raw stopped records include elapsed time and completed event counts.
- Peer runs used Ben’s `measurement.metrics.timed_replay` with thin dispatcher adapters, including a method lookup in each peer call. These are replay timings and exclude separate latency and memory instrumentation. Peer A then B ran sequentially per dataset, with Joga’s batch first and Jiaxin’s batch second on 3 December 2026. Recorded environment was CPython 3.14.7 on macOS 15.5 arm64.
- The upstream submission paths matched the local peer files at comparison time. Upstream main was `0325907cb0a6cc3cd1f292fca095b52d9343ac97`. The latest commits touching the two submission paths were `9fd9513017f55b1565d4118b9b3266dba995b187` for Joga and `de09af333bd6d537315e3a517b49d1390b666115` for Jiaxin. The raw artifact includes hashes for the measured engine files. Ben’s historical timings use measurement commit `e3a5ee630b7d221722953b953bb9ae2c5cd9acc5` and the same recorded platform and Python version.

## Correctness

For each of 30 datasets per peer, both engines processed the first 1,000 events alongside Ben’s revised engine. The checker compared each result dictionary, including ordered fills, verified that input events were unchanged, and compared the canonical post-event book after each event. It normalized `seq` and `arrival_seq` and the shape of the book before comparing order IDs, sides, prices, remaining quantities, and arrival sequence. All 60 peer and dataset checks passed, covering 120,000 peer engine event comparisons. This evidence covers the tested prefixes.

## Reproduction and evidence

From the Assignment 1 directory, run `python3 tools/check_peer_benchmark.py`
to verify the input hashes against the archive, check repeat and correctness
coverage, and recompute every displayed median and sample SD. GitHub Actions
runs this verification on the Assignment 1 branch using the saved evidence.

From Ben’s Assignment 1 directory, regenerate the inputs with the original generator.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/prepare_benchmarks.py \
  --profile canonical --sizes 10000 100000 --seeds 42 43 44 --skip-special
```

Load each `stream__*.jsonl.gz` dataset with `measurement.datasets.load_dataset` to verify its event hash. Adapt Joga’s `orderbook.baseline.OrderBook` and `orderbook.revised.OrderBook` by forwarding `ProcessEvent` to `process_event`. Adapt Jiaxin’s `lob.book_a.OrderBookA` and `lob.book_b.OrderBookB` by forwarding `ProcessEvent` to `process`. Use Joga’s `inspect_book` or Jiaxin’s `snapshot` for the untimed correctness pass. Warm a separate book on each input prefix, then call `timed_replay(book_class, events, 5.0)` five times per engine and input. Read Ben’s historical timing rows using `experiment = stream`, `phase = engine_replay`, `measurement_kind = timing`, and the two event counts. Group all results by submission, version, workload, and event count. Compute `statistics.median` and `statistics.stdev` on completed `elapsed_seconds` values.

- [Peer raw repeats, source hashes, input hashes, and correctness outcomes](results/peer_benchmark_raw.json)
- [Ben’s historical raw timing archive](results/raw_measurements.json.gz)
- [Original measurement plan](MEASUREMENT_PLAN.md)
