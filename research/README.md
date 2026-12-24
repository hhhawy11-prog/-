# Validation notes

This folder keeps the independent checks behind the offline holiday data.
**Nothing here is needed at app runtime** — the app only reads
`MonoCalendar/Resources/holidays.json` and `solar_terms.json`.

| File | Purpose |
| --- | --- |
| `_pydeps_extract/lunar_python-1.5.0/` | Pure-Python lunar calendar used as a second implementation for solar terms and validation (MIT, see its `LICENSE`) |
| `lunar-validation.txt` | Spot checks for 2024–2030 lunar festivals against Lunar Python |
| `remote_engine_check.py` | Builds a standalone Swift harness and runs the real engine on Compiler Explorer's Swift 5.10 (Linux) |
| `remote_engine_check_result.json` | Last run result: all checks passed, 0 failures |

The Python maintenance scripts live in `tools/`. The iOS app itself has no
Python, network or third-party runtime dependency.
