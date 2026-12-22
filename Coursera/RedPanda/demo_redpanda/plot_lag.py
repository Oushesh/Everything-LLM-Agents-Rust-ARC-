"""
Polls Redpanda consumer lag metrics, writes lag_metrics.csv, and saves a lag curve PNG.
Supports both interactive mode (Ctrl+C to stop) and headless test mode (--stop-when-drained).
"""

import argparse
import csv
import re
import signal
import time
import urllib.request
import matplotlib.pyplot as plt

METRICS_URL = "http://localhost:9644/public_metrics"
GROUP = "rag-worker-group"
TOPIC = "events.raw"

COMMITTED_RE = re.compile(
    rf'redpanda_kafka_consumer_group_committed_offset\{{[^}}]*redpanda_group="{GROUP}"[^}}]*redpanda_topic="{TOPIC}"[^}}]*\}}\s+([0-9.eE+-]+)'
)
HWM_RE = re.compile(
    rf'redpanda_kafka_max_offset\{{[^}}]*redpanda_topic="{TOPIC}"[^}}]*\}}\s+([0-9.eE+-]+)'
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Poll and plot Redpanda consumer lag.")
    parser.add_argument("--csv", default="lag_metrics.csv", help="Output CSV path")
    parser.add_argument("--out", default="lag_curve.png", help="Output PNG path")
    parser.add_argument("--poll-interval", type=float, default=1.0, help="Seconds between polls")
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=0.0,
        help="Stop automatically after N seconds (0 = unlimited)",
    )
    parser.add_argument(
        "--stop-when-drained",
        action="store_true",
        help="Stop automatically once lag spikes above 0 and drains back to 0",
    )
    return parser.parse_args()


def get_total_lag() -> float:
    try:
        with urllib.request.urlopen(METRICS_URL, timeout=2) as resp:
            text = resp.read().decode("utf-8")
        committed = sum(float(m) for m in COMMITTED_RE.findall(text))
        hwm = sum(float(m) for m in HWM_RE.findall(text))
        return max(0.0, hwm - committed)
    except Exception:
        return 0.0


def main() -> None:
    args = parse_args()

    # Handle SIGTERM the same way as Ctrl+C so headless runs always save the plot
    def _handle_sigterm(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, _handle_sigterm)

    timestamps, lags = [], []
    start = time.time()
    seen_spike = False
    zero_streak = 0

    print(
        f"Polling {METRICS_URL} for group '{GROUP}' on topic '{TOPIC}'... "
        f"Press Ctrl+C to stop & plot."
    )
    try:
        with open(args.csv, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["elapsed_sec", "total_lag"])
            while True:
                elapsed = round(time.time() - start, 1)
                lag = get_total_lag()
                timestamps.append(elapsed)
                lags.append(lag)
                writer.writerow([elapsed, lag])
                f.flush()
                print(f"t={elapsed:5.1f}s | lag={int(lag)}", flush=True)

                if lag > 0:
                    seen_spike = True
                    zero_streak = 0
                elif seen_spike:
                    zero_streak += 1

                if args.stop_when_drained and seen_spike and zero_streak >= 2:
                    print("\nLag drained back to 0 — stopping and generating chart...")
                    break
                if args.max_seconds > 0 and elapsed >= args.max_seconds:
                    print(f"\nReached max duration ({args.max_seconds}s) — stopping and generating chart...")
                    break

                time.sleep(args.poll_interval)
    except KeyboardInterrupt:
        print("\nStopping and generating chart...")

    if timestamps:
        plt.figure(figsize=(10, 4.5))
        plt.plot(timestamps, lags, color="#2563eb", linewidth=2.2, label="Consumer Lag")
        plt.fill_between(timestamps, lags, color="#2563eb", alpha=0.12)
        plt.title(f"Redpanda Consumer Lag Spike & Drain ({GROUP})")
        plt.xlabel("Elapsed Time (seconds)")
        plt.ylabel("Unprocessed Messages (LAG)")
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.legend()
        plt.tight_layout()
        plt.savefig(args.out, dpi=150)
        print(f"Saved {args.out} and {args.csv}")


if __name__ == "__main__":
    main()
