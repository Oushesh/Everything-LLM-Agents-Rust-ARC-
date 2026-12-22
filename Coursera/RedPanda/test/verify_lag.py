#!/usr/bin/env python3
"""
Layer 2: Deterministic assertions on the burst-absorption experiment outputs
(lag_metrics.csv and lag_curve.png).
"""

import argparse
import csv
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    default_artifacts = Path(__file__).resolve().parent / "artifacts"
    parser = argparse.ArgumentParser(description="Verify Redpanda burst experiment outputs.")
    parser.add_argument("--csv", type=Path, default=default_artifacts / "lag_metrics.csv")
    parser.add_argument("--png", type=Path, default=default_artifacts / "lag_curve.png")
    parser.add_argument("--burst-count", type=int, default=500)
    parser.add_argument("--min-peak-ratio", type=float, default=0.3)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    failures: list[str] = []

    if not args.csv.exists():
        print(f"FAIL: CSV file missing at {args.csv}")
        return 1

    if not args.png.exists() or args.png.stat().st_size < 1024:
        failures.append(f"PNG missing or too small (<1KB): {args.png}")

    rows: list[tuple[float, float]] = []
    with args.csv.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((float(row["elapsed_sec"]), float(row["total_lag"])))

    if len(rows) < 3:
        print(f"FAIL: Expected at least 3 metric samples, got {len(rows)}")
        return 1

    baseline_t, baseline_lag = rows[0]
    peak_t, peak_lag = max(rows, key=lambda r: r[1])
    final_t, final_lag = rows[-1]

    if baseline_lag != 0:
        failures.append(
            f"Dirty baseline: expected lag=0 at t={baseline_t}s, got {int(baseline_lag)}"
        )

    min_expected_peak = args.burst_count * args.min_peak_ratio
    if peak_lag < min_expected_peak:
        failures.append(
            f"Burst spike too low: peak_lag={int(peak_lag)} < expected >= {int(min_expected_peak)} "
            f"(burst_count={args.burst_count})"
        )

    if final_lag != 0:
        failures.append(
            f"Did not drain to 0: final_lag={int(final_lag)} at t={final_t}s (peak was {int(peak_lag)} at t={peak_t}s)"
        )

    drain_duration = max(0.001, final_t - peak_t)
    drain_rate = (peak_lag - final_lag) / drain_duration

    print("=== [Layer 2] Experiment Verification Summary ===")
    print(f"  Samples      : {len(rows)} (0.0s -> {final_t}s)")
    print(f"  Baseline lag : {int(baseline_lag)} at t={baseline_t}s")
    print(f"  Peak lag     : {int(peak_lag)} at t={peak_t}s")
    print(f"  Final lag    : {int(final_lag)} at t={final_t}s")
    print(f"  Drain rate   : {drain_rate:.1f} msg/s")
    print(f"  PNG artifact : {args.png} ({args.png.stat().st_size if args.png.exists() else 0} bytes)")

    if failures:
        print("\nFAILURES:")
        for msg in failures:
            print(f"  - {msg}")
        return 1

    print("\nPASS: All deterministic lag-curve assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
