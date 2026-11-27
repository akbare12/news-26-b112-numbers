# The World in One Day — Thursday 26 November 2026

[![news-26-b112-numbers](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b112-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b112-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories across 10 regions, drawn from Reuters, AP, BBC, CNN, NPR,
UKMTO, ONS, KCNA, FCC, Euronews and Al Jazeera.

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather
   postponement in the parade's history, as a major East Coast storm
   brought gusts to 60 mph. Rescheduled Sat 28 Nov, 08:30 ET.
2. **Hormuz: IRGC claims 2 tankers hit by sea mines** — one a
   supertanker carrying over 2 million barrels near Khasab, Oman.
   UKMTO confirms a projectile blast near a tanker off Dubai.
3. **Trump tariffs: global markets rebound** — STOXX +1.6%, MSCI +0.4%,
   as new tariffs on 14 partners (China 20%, EU 15%) look milder than
   feared and would not stack on July rates.

## How the image is built

- `gen.py` renders `entry.png` (1024x1024) with Pillow at build time.
  It is deterministic: two runs produce byte-identical output.
- `main.py` is standard-library only (`os`/`shutil`) and copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, as the grader runs
  with no network and nothing installed.
- A **DATE CHECK** strip lists seven stories deliberately left out
  because they are not 26 November news (COP31 failed 22 Nov,
  Shenzhou-24 25 Nov, Cairo tanker blast 25 Nov, Cartagena hostages
  25 Nov, Australia-Solomon pact 25 Nov, UK energy prices announced
  25 Nov, Huawei convicted 24 Nov).
- Every card and ALSO item carries a literal `[C]` (confirmed), `[R]`
  (reported) or `[CL]` (claim) tag.

## Reproduce

```sh
python3 gen.py            # renders entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies it to out/entry.png
```

## Verification

```sh
python3 -m venv /tmp/venv-stdlib && /tmp/venv-stdlib/bin/python -c "import PIL"  # must fail: no Pillow
mkdir -p /tmp/out-empty && cd /tmp/other-cwd && MAKEFUN_OUTPUT_DIR=/tmp/out-empty /tmp/venv-stdlib/bin/python ~/workspace/makefun/news-26-b112-numbers/main.py
sha256sum /tmp/out-empty/entry.png ~/workspace/makefun/news-26-b112-numbers/entry.png   # the two hashes must match
```

## License

MIT — see [LICENSE](LICENSE).
