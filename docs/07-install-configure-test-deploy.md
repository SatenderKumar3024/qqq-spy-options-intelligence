[← Home](../README.md) · [← 6. The seven-page report](06-report.md) · **Guide 7 of 8** · [8. What is real →](08-what-is-real.md)

# 7. Install, configure, test, deploy

## Install

Needs Python 3.12 or newer. On Windows, use `.venv\Scripts\activate` in place of the `source` line.

```bash
git clone https://github.com/SatenderKumar3024/qqq-spy-options-intelligence.git
cd qqq-spy-options-intelligence
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

| Command | Result |
|---|---|
| `python -m open_ois` | Four plans and one decision, from invented data |
| `python -m open_ois monitor` | One plan followed from trigger to target 2 |
| `python -m open_ois report` | The report as HTML in `runs/`, plus the PDF if Playwright is installed |

For the PDF: `pip install -r requirements-pdf.txt`, then `playwright install chromium`. To use a browser you already have, add `--browser /path/to/chrome`.

## Configure

Change [`config/settings.json`](../config/settings.json). [Every setting is listed here](source/08-settings.md).

⚠️ `mandatory_exit` is empty because the owner has not chosen a time. The report prints `PENDING` until it is set.

## Use it with real data

1. Connect your market-data apps inside an AI app that supports MCP.
2. Attach the [master prompt](../prompts/OPEN_OIS_MASTER_PROMPT_v4.1.txt) and say: *Run OPEN OIS for the next US session.*
3. Build the snapshot with the adapters, then:

```python
from open_ois.pipeline import analyse
from open_ois.report.render import to_html, to_pdf

result = analyse(snapshot)
result["snapshot"] = snapshot
to_pdf(to_html(result), "report.pdf")
```

There is no one-click collector yet. Step 3 is done by the AI agent or by you.

## Test

```bash
python -m unittest discover -s tests -t .
```

| File | Checks |
|---|---|
| [`test_formulas.py`](../tests/test_formulas.py) | One known answer for each of the 131 formulas |
| [`test_system.py`](../tests/test_system.py) | Plans, gates, monitor, adapters, report |
| [`test_repository.py`](../tests/test_repository.py) | Registries, links, pictures, no secrets |

After you edit `config/`, rebuild the pictures and tables: `python tools/build_visuals.py`, then `python tools/build_docs.py`.

## Deploy

| Target | State |
|---|---|
| Your computer | ✅ Works now |
| GitHub Actions tests | ✅ Workflow included; see the Actions tab for its result |
| Dashboard on GitHub Pages | 🟠 File ready. Turn it on: **Settings → Pages → Deploy from a branch → main → /docs** |
| Scheduled 09:10 ET run | ⚪ Designed only |
| Live alerts, database, cloud server | ⚪ Designed only |

**Never commit** passwords, tokens, account numbers or downloaded market data. `.gitignore` blocks `.env`, `/data/` and `/runs/`.

---

[← Home](../README.md) · [← 6. The seven-page report](06-report.md) · **Guide 7 of 8** · [8. What is real →](08-what-is-real.md)
