# The World in One Day — Thursday 3 December 2026

A make.fun `news-image-20261203` entry: one 1024×1024 front page summing
up the world's news of Thursday 3 December 2026.

- **30 stories, 11 regions** — Europe, Middle East, South Asia, East Asia,
  North America, Africa, Latin America, Oceania, Space, Climate, World.
- **10 drawn scenes** — 3 big hero scenes (the Kyiv mall strike, NASA's
  Europa Clipper Earth flyby, Kim Jong Un ending his China visit), 6 mini
  scenes (Riyadh debris, Gaza tents, Hormuz tanker, Delhi parliament,
  Nepal flood, Mauritania boat) and a schematic world map with numbered
  dots, plus a big-number strip (25 killed in Ukraine, November
  2.05 °C above pre-industrial, 3,915 Nepal flood dead, 100+ feared dead
  off Mauritania, 4 hurt in Riyadh) and a date-check box.
- Every story happened, or was first reported, on 3 December 2026;
  the date-check box says so where a story's background is older
  (Kim's visit ended 3 Dec, arrived 1 Dec; Buffett died 1 Dec,
  tributes paid 3 Dec; November's 2.05 °C is preliminary Copernicus data).

## Files

- `main.py` — the entrypoint (standard library only): copies `entry.png`
  to `/output/entry.png`.
- `generate.py` — draws the page with Pillow and writes `entry.png`.
  Run it to rebuild the image: `python3 generate.py`.
- `entry.png` — the rendered front page (1024×1024, < 1 MiB).

## Verification

- Two runs of `generate.py` write byte-identical PNGs.
- Two runs of `main.py` write byte-identical outputs.
- Image: 1024×1024, PNG, under 1 MiB.

## Sources

BBC, Reuters, AP, Al Jazeera, NASA, Copernicus, CNBC, Straits Times,
Just Security, and the outlets named beside each story in the image.
