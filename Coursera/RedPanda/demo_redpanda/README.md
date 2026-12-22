# Redpanda Burst Absorption Demo

Demonstrates Redpanda buffering a sudden 5,000-event burst while a slow consumer (`~20 msg/s`) drains the backlog with zero dropped events, and plots the resulting consumer lag spike and drain curve.

## Files

- `../docker-compose.yml` — Local Redpanda broker (`localhost:19092`, metrics on `localhost:9644`)
- `../burst.yaml` — Redpanda Connect pipeline that fires 5,000 events at maximum speed (`interval: 0s`)
- `../sim.yaml` — Steady-state producer (`5 events/s`)
- `../Makefile` — Task runner combining the experiment steps (zero extra installs)
- `../justfile` — Modern, ergonomic task runner (`brew install just`)
- `../mprocs.yaml` — Interactive TUI to run all processes side-by-side (`brew install mprocs`)
- `slow_consumer.py` — Consumer in group `rag-worker-group` (`50ms` simulated work per event)
- `plot_lag.py` — Polls Redpanda Prometheus metrics every 1s, writes `lag_metrics.csv`, and saves `lag_curve.png` on `Ctrl+C`

## Quick Run (Makefile)

From the parent `RedPanda/` directory:

```bash
cd ..
make experiment
```

This starts Redpanda, launches `slow_consumer.py` in the background, triggers `burst.yaml` after 3 seconds, and runs `plot_lag.py` in the foreground. Wait for `lag` to drain back to `0`, then press `Ctrl+C` to stop and generate `lag_curve.png` and `lag_metrics.csv`.

Other useful targets from `RedPanda/`:

```bash
make help       # List all targets
make up         # Start Redpanda
make consumer   # Run slow_consumer.py
make plot       # Run plot_lag.py
make burst      # Run rpk connect run burst.yaml
make sim        # Run rpk connect run sim.yaml
make down       # Stop Redpanda
```

## Alternative Runners (`just` & `mprocs`)

From `RedPanda/`:

- **With `just`** (`brew install just`):
  ```bash
  just             # List all recipes
  just experiment  # Run full burst experiment in one terminal
  just tui         # Launch mprocs TUI
  ```
- **With `mprocs`** (`brew install mprocs`, provided by `dekit`):
  ```bash
  mprocs           # Launches Redpanda, consumer, and plotter from mprocs.yaml
  mprocs --just    # Alternatively, load all justfile recipes into the TUI
  ```
  Select `burst` and press `s` to fire the 5,000-event burst; once lag drains, select `plotter` and press `k` (sends `SIGINT` so `lag_curve.png` is saved).

## Manual Step-by-Step Run

Run these from `RedPanda/demo_redpanda/` in separate terminals:

1. **Start Redpanda**
   ```bash
   docker compose -f ../docker-compose.yml up -d
   ```

2. **Start the slow consumer** (Terminal 1)
   ```bash
   uv run slow_consumer.py
   ```

3. **Start the lag plotter** (Terminal 2)
   ```bash
   uv run plot_lag.py
   ```

4. **Trigger the 5,000-event burst** (Terminal 3)
   ```bash
   rpk connect run ../burst.yaml
   ```

5. **Generate the plot**
   Watch the lag spike and drain in Terminal 2. Once lag returns to `0`, press `Ctrl+C` in Terminal 2 to save `lag_curve.png` and `lag_metrics.csv`.
