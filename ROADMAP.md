[← Home](README.md)

# Roadmap

![Roadmap](docs/images/13-roadmap.svg)

| Step | Work | Finished when |
|---:|---|---|
| 1 | Save every plan and its result | Plans cannot be edited after publishing |
| 2 | Build a collector on official read-only APIs | One command creates a snapshot |
| 3 | Backtest with spreads and fees | At least 100 past sessions, including losing ones |
| 4 | Calibrate probabilities | Results hold on sessions the model has not seen |
| 5 | Attach a live feed to the monitor | Alerts arrive on time and never repeat |
| 6 | Schedule and deploy | A failed run sends a warning |

**Steps 5 and 6 should wait for step 3.** Automating an untested plan only makes mistakes faster.

Not planned: automatic orders, account access or position sizing.
