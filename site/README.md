# Project website

```bash
python3 site/serve.py
```

Then open http://localhost:8447. Press Control-C to stop it.

- **This computer only.** It listens on `127.0.0.1`. It needs nothing installed beyond Python 3.
- **Read-only.** Pages come from `STATUS.md`, `LOG.md`, `COSTS.md`, `research/START-HERE.md`, `research/step2-plan.md`, `results/` and `previews/`. The open page checks them every 30 seconds.
- **New pushes show up too.** While a page is open, it checks GitHub once a minute and shows the newer version of a file. It keeps this in its own bookmark (`refs/site/main`) and never changes the checked-out files.
- **Money:** Run 01 comes from `COSTS.md`. Lines like `Step 2: $1.20 of $5` come from the Spent parts of `STATUS.md`. The $30 limit is in `config.json`.
- **Step 2 results** appear when `results/step-02/README.md` exists. Until then the page shows an empty spot.
- **Hidden:** keys, tokens, emails, IP addresses, Pod ids and private folder paths are removed before text reaches the page.
- **Written by hand:** only the Learn and Credits pages.
