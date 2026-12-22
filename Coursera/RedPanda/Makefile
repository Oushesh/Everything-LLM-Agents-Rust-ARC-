.PHONY: help up down topic consumer plot burst sim experiment

DEMO_DIR := demo_redpanda
BROKERS  := localhost:19092
TOPIC    := events.raw

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  make %-12s %s\n", $$1, $$2}'

up: ## Start Redpanda broker in the background
	docker compose up -d

down: ## Stop Redpanda broker
	docker compose down

topic: ## Ensure the events.raw topic exists
	rpk topic create $(TOPIC) --brokers $(BROKERS) || true

consumer: ## Run the slow consumer (~20 msg/s)
	uv run --directory $(DEMO_DIR) slow_consumer.py

plot: ## Poll Redpanda metrics and plot lag curve on Ctrl+C
	uv run --directory $(DEMO_DIR) plot_lag.py

burst: ## Fire 5,000-event burst using burst.yaml
	rpk connect run burst.yaml

sim: ## Stream steady-state traffic (5 events/s) using sim.yaml
	rpk connect run sim.yaml

experiment: up ## Run full burst experiment (consumer + plotter + burst) in one terminal
	@bash -euo pipefail -c '\
		echo "Waiting for Redpanda metrics endpoint..."; \
		for i in $$(seq 1 30); do \
			curl -sf http://localhost:9644/public_metrics >/dev/null && break; \
			sleep 1; \
		done; \
		rpk topic create $(TOPIC) --brokers $(BROKERS) 2>/dev/null || true; \
		uv run --directory $(DEMO_DIR) slow_consumer.py & \
		CONSUMER_PID=$$!; \
		(sleep 3 && echo ">>> Firing 5,000-event burst (burst.yaml)..." && rpk connect run burst.yaml) & \
		BURST_PID=$$!; \
		cleanup() { kill $$CONSUMER_PID $$BURST_PID 2>/dev/null || true; }; \
		trap cleanup EXIT; \
		echo ">>> Starting plotter (press Ctrl+C once lag drains to save $(DEMO_DIR)/lag_curve.png)..."; \
		uv run --directory $(DEMO_DIR) plot_lag.py \
	'
