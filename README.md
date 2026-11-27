# The World Today — 26 November 2026

[![Competition](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/quick-gecko-11-5515/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/quick-gecko-11-5515/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

A single-image editorial broadsheet front page summarising the major global news of **Thursday, 26 November 2026** for the `news-image-20261126` make.fun competition.

![The World Today — 26 November 2026](entry.png)

## Stories & Sources

- **Lead — Kuwait · Gulf Escalation:** *Iran Drone Strike Kills Two Italians in Kuwait.* Drones blamed on Iran struck a Kuwaiti air-defence station, killing two Rheinmetall Italia technicians and wounding two others; Tehran denied any role. Sources: Reuters, CNN, Wall Street Journal, ANSA (26 Nov 2026).
- **Left Panel — Geneva · World Chess Championship:** *Game 3: 60-Move Draw — Still 1.5–1.5.* Gukesh's Rio de Janeiro Variation surprise put Sindarov down to six seconds at move 40 before a nearly five-hour battle ended in a draw; Friday is a rest day ahead of Game 4 on Saturday with Gukesh playing White. Sources: Chess.com, ChessBase India (26 Nov 2026).
- **Right Panel — Bogor · Gold Mine Flood:** *Pongkor Toll Rises: 13 Dead, 13 Still Trapped.* The death toll from Monday's flood at the illegal gold mine rose to 13, with 13 miners still trapped 100 metres underground as heavy rain forced rescuers to pause operations on Thursday. Sources: Reuters, BBC Indonesia (26 Nov 2026).
- **Briefs:**
  - *ECB Picks Spain's de Cos to Succeed Lagarde* — Eurozone leaders selected Spain's Pablo Hernández de Cos as the next European Central Bank president (AP, 26 Nov 2026).
  - *EU Split Over $49bn Ukraine Loan* — European Union leaders remained divided over budget spending and a $49 billion loan for Ukraine (AP, 26 Nov 2026).
- **Footer Wire:** *Houthis Hit Aramco's Jazan Refinery — One Worker Killed* (Reuters, 26 Nov 2026).

## How It Works

- `compose.py` renders the `1024x1024` front-page graphic (`entry.png`) deterministically using Pillow (`PIL`) and system DejaVu fonts together with the three editorial photographs stored in `assets/`.
- `main.py` uses only the Python standard library to copy the pre-rendered `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (defaulting to `/output/entry.png`) with zero network access.

## Verification

- **Format:** PNG (RGB, 8-bit)
- **Dimensions:** `1024 x 1024`
- **File size:** `683,919` bytes (`667.89 KiB`, well below the 1 MiB / `1,048,576`-byte limit)
- **SHA-256:** `b8c7cdbe07c35ca8ff16a561df75f82e3409a798709f462d2f0b4949b5f7dfac`
- **Determinism:** Verified byte-identical across repeated `compose.py` renders and repeated `main.py` runs into separate `MAKEFUN_OUTPUT_DIR` targets.
