#!/usr/bin/env bash
set -euo pipefail

# Layer 1: Deterministic, headless burst-absorption experiment runner.
# Resets topic state, runs consumer + burst + plotter with auto-stop, and saves artifacts.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEMO_DIR="$ROOT_DIR/demo_redpanda"
OUT_DIR="${OUT_DIR:-$ROOT_DIR/test/artifacts}"

BROKERS="${BROKERS:-localhost:19092}"
TOPIC="${TOPIC:-events.raw}"
BURST_COUNT="${BURST_COUNT:-500}"
CONSUMER_DELAY_SEC="${CONSUMER_DELAY_SEC:-0.01}"
MAX_SECONDS="${MAX_SECONDS:-30}"
POLL_INTERVAL="${POLL_INTERVAL:-0.5}"

mkdir -p "$OUT_DIR"

echo ">>> [Layer 1] Ensuring Redpanda is running..."
docker compose -f "$ROOT_DIR/docker-compose.yml" up -d

echo ">>> [Layer 1] Waiting for Redpanda metrics endpoint..."
for _ in $(seq 1 30); do
    curl -sf http://localhost:9644/public_metrics >/dev/null && break
    sleep 1
done

echo ">>> [Layer 1] Resetting topic '$TOPIC' for a clean 0-lag baseline..."
rpk topic delete "$TOPIC" --brokers "$BROKERS" >/dev/null 2>&1 || true
sleep 1
rpk topic create "$TOPIC" --brokers "$BROKERS" >/dev/null

echo ">>> [Layer 1] Starting slow_consumer.py (CONSUMER_DELAY_SEC=$CONSUMER_DELAY_SEC)..."
CONSUMER_DELAY_SEC="$CONSUMER_DELAY_SEC" uv run --directory "$DEMO_DIR" slow_consumer.py &
CONSUMER_PID=$!

(
    sleep 2
    echo ">>> [Layer 1] Firing burst (BURST_COUNT=$BURST_COUNT)..."
    BURST_COUNT="$BURST_COUNT" rpk connect run "$ROOT_DIR/burst.yaml"
) &
BURST_PID=$!

cleanup() {
    kill "$CONSUMER_PID" "$BURST_PID" 2>/dev/null || true
    wait "$CONSUMER_PID" "$BURST_PID" 2>/dev/null || true
}
trap cleanup EXIT

echo ">>> [Layer 1] Running headless plotter (stop-when-drained, max=${MAX_SECONDS}s)..."
uv run --directory "$DEMO_DIR" plot_lag.py \
    --stop-when-drained \
    --max-seconds "$MAX_SECONDS" \
    --poll-interval "$POLL_INTERVAL" \
    --csv "$OUT_DIR/lag_metrics.csv" \
    --out "$OUT_DIR/lag_curve.png"
