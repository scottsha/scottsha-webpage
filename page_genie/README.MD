# page_genie

Pure Python (standard library) static generator for `scottsha.com`.

## Usage

```bash
python3 page_genie/pagegenie.py
```

To also verify external links in `tome_of_links.csv`:

```bash
python3 page_genie/pagegenie.py --check-links
```

## Content files

- `tome.csv` — Homepage tiles, papers, and posters (displayed in row order).
- `tome_of_links.csv` — Curated links for `mathings.html`.
