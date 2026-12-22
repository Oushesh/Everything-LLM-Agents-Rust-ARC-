'''
This is a plot_lag which helps to visualise the different
lag and where it occurred.
'''

import csv
import re
import time
import urllib.request
import matplotlib.pyplot as plt

METRICS_URL = "http://localhost:9644/public_metrics"
GROUP = "rag-worker-group"
TOPIC = "events.raw"
CSV_FILE = "lag_metrics.csv"

COMMITTED_RE = re.compile(
    rf'redpanda_kafka_consumer_group_committed_offset\{{[^}}]*redpanda_group="{GROUP}"[^}}]*redpanda_topic="{TOPIC}"[^}}]*\}}\s+([0-9.eE+-]+)'
)
HWM_RE = re.compile(
    rf'redpanda_kafka_max_offset\{{[^}}]*redpanda_topic="{TOPIC}"[^}}]*\}}\s+([0-9.eE+-]+)'
)

def get_total_lag() -> float:
    try:
        with urllib.request.urlopen(METRICS_URL, timeout=2) as resp:
            text = resp.read().decode("utf-8")
        committed = sum(float(m) for m in COMMITTED_RE.findall(text))
        hwm = sum(float(m) for m in HWM_RE.findall(text))
        return max(0.0, hwm - committed)
    except Exception:
        return 0.0

timestamps, lags = [], []
start = time.time()

print(f"Polling {METRICS_URL} for group '{GROUP}' on topic '{TOPIC}'... Press Ctrl+C to stop & plot.")
try:
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["elapsed_sec", "total_lag"])
        while True:
            elapsed = round(time.time() - start, 1)
            lag = get_total_lag()
            timestamps.append(elapsed)
            lags.append(lag)
            writer.writerow([elapsed, lag])
            print(f"t={elapsed:5.1f}s | lag={int(lag)}")
            time.sleep(1.0)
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
    plt.savefig("lag_curve.png", dpi=150)
    print("Saved lag_curve.png and lag_metrics.csv")