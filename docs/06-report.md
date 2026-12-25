[← Home](../README.md) · [← 5. Entry, gates and monitor](05-entry-gates-and-monitor.md) · **Guide 6 of 8** · [7. Install, configure, test, deploy →](07-install-configure-test-deploy.md)

# 6. The seven-page report

[![All seven pages](sample-report/preview.png)](sample-report/README.md)

[Open the pages full size](sample-report/README.md) · [Download the sample PDF](sample-report/OPEN_OIS_SAMPLE_DEMO.pdf)

| Page | Title | Shows |
|---:|---|---|
| 1 | Cover | Decision headline, dates, contents |
| 2 | Macro and timeframes | Rates, calendar, eight timeframes |
| 3 | Charts, volume and GEX | Candles, VWAP, gamma by strike |
| 4 | Options chain | Both chains, four contracts, liquidity |
| 5 | Scenarios | Numbered CALL and PUT paths |
| 6 | Price maps | Ladders, levels, confluence, flow |
| 7 | Trade plan | Four setups, gates, final verdict |

## The template

- [`report.css`](../open_ois/report/report.css): colours, sizes and boxes
- [`render.py`](../open_ois/report/render.py): the seven pages and their charts

Navy, gold, green for CALL, red for PUT, amber for waiting. Every colour also has a word, so the report works in black and white.

`to_pdf` checks every page before it prints and reports how much free space is left. A negative number means a page is too full.

---

[← Home](../README.md) · [← 5. Entry, gates and monitor](05-entry-gates-and-monitor.md) · **Guide 6 of 8** · [7. Install, configure, test, deploy →](07-install-configure-test-deploy.md)
