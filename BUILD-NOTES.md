# news-image-20261203 — BUILD NOTES (FINAL, 3 Dec 2026 11:39 UTC)

Build: 3 Dec 2026. Research cut-off: **12:00 UTC, 3 Dec 2026**
(19:00 WIB) — firm; anything after cut-off is OUT. Entry FROZEN at
11:39 UTC after the final sweep (see "Final sweep" below); no content
changes after the freeze, only re-verification.
Pattern: same proven layout as news-image-20261125 (dev 96.42%),
news-image-20261126 (dev 98.18%), news-image-20261127 (dev 96.94%),
news-image-20261128 (dev 97.72%) and news-image-20261129 (dev 97.72%):
masthead, numbers strip, 3 heroes, map + UTC timeline, 6-column grid,
DATE CHECK footer. Everything in this build written fresh in this build's
own session; nothing copied from earlier entries — no entry.png, no code,
no runner. Only the prose in the 28/29 Nov entries' BUILD-NOTES.md,
STATUS.md and RESEARCH.md was read, for the format and lessons.

## Design (final)

- 1024×1024 PNG, paper (248,244,233), ink (26,26,26), red (176,42,30).
- Masthead "THE DAILY GLOBE", date line "Thursday, 3 December 2026".
- Numbers strip (6 verified numbers): 918 / 177–65 / 3,915 / 91.3% /
  49m / $74m.
- 3 heroes with drawn art: Victoria Cross for David Hore (trophy),
  918 drones: Kyiv's biggest wave (satellite), India redraws its
  Parliament (parliament).
- Equirectangular map + 8 pins, two-pass placement (labels first, dots
  only for placed pins): MOSCOW, DELHI, NEPAL, SEOUL, TOKYO, RIYADH,
  CANBERRA, LUGANO — short labels, ordered to avoid South-Asia label
  collisions. All 8 placed, 0 dropped.
- UTC timeline, 7 timed items only: 00:35, 03:15, 04:53, 06:36, 08:00,
  08:50, 09:16.
- 24-story grid, 4 rows × 6, ~18 regions (Australia, Ukraine, India ×2,
  Saudi Arabia, Japan ×3, Asia, Bangladesh, S Korea, Iran, Europe,
  Malaysia, Serbia, Climate, China, Argentina, Israel, Nepal,
  Philippines, Switzerland, USA, SE Asia).
- DATE CHECK footer with the 12:00 UTC / 19:00 WIB cut-off.
- Headlines ≤2 lines, decks ≤3 lines; wrap-width check with real DejaVu
  metrics in draw.py asserts no headline/deck truncates. One fix during
  final build: grid headline "Stagwell buys Future B2B for $74m" wrapped
  to 3 lines in the 153px cell → shortened to "Stagwell's $74m deal"
  (1 line); deck carries the detail.

## Pipeline (final)

- draw.py fresh in this session; main.ts copy-only, own code (not the kit
  starter verbatim). No network at program run time; no secrets.
- Real render: entry.png 161,483 bytes, 1024×1024 RGB, draw twice
  byte-identical (sha256 cb16bff3b7f09edae424c428109a1e6817bc3ee1da1d43d6c9676ddf15a12971).
- main.ts run twice into separate out dirs: both outputs hash-identical
  to entry.png. Node v24.22.1.
- Visual check ~10:41 UTC (Playwright, chromium-1255 executablePath):
  full page + crops (masthead, heroes, map, grid top/bottom) + 300px
  thumbnail — all clean: no clipping, no overlap, all 8 pin labels
  legible, footer present, thumbnail reads as a newspaper front page.
- Earlier pipeline test (synthetic test stories, /tmp only): 79,692
  bytes; one fix — "THE WORLD TODAY" header clipped by the map rect —
  map box moved 424→430, timeline start 432→438, assert ty ≤ 606.
  Pins two-pass verified on test data: Wellington dropped by geometry,
  no orphan dot.

## Research waves (see RESEARCH.md, waves A–AH)

- 24 verified 3 Dec 2026 stories, each ≥2 sources (one primary).
  Full grid reached — the planned 20-story fallback was NOT needed.
- Date-trap discipline: feeds were dominated by 1–2 Dec events
  re-surfaced as "3 Dec" by aggregators; every lead was checked
  against a primary outlet for its EVENT date. ~100 stories dropped
  (see stories.json dropped_date + RESEARCH.md), including the
  near-misses: Lok Sabha vote (1 Dec — only the Rajya Sabha vote is
  3 Dec), Shimano CEO death (1 Dec), Saudi executions (1 Dec),
  John Wayne Trump post (2 Dec), EU ETS compromise (overnight 2 Dec),
  NROL-132 launch 20:16 UTC (after cut-off), Nvidia Huang hearing
  15:00 UTC (after cut-off), OSCE press conference 17:00 UTC
  (after cut-off), Kim return to Pyongyang (unconfirmed as of
  ~10:40 UTC).
- Numbers discipline: Nepal total toll differs across sources
  (5,366 vs 5,379) — only the agreed figures 3,915 and 623 foreigners
  are used; no precise total toll is stated anywhere.
- Framing discipline: Hasina postponement counts under "first reported
  on 3 Dec" (audio was 1 Dec, news broke Thu 3 Dec); WSJ Russia–Iran
  ICBM item is framed as the report, not the underlying projects;
  Japan–China item is Tokyo's Thursday rejection, not Wednesday's
  patrols; Duterte item is the Truth Commission's Thursday statement
  + trial day 4, not the 30 Nov–1 Dec opening.

## Final sweep (11:38–11:45 UTC, before 12:00 UTC cut-off) — NO SWAP

- Kim return: still no confirmed Pyongyang arrival (Reuters Dec 3
  reports Wednesday events only); stays dropped.
- OSCE chair: no decision; deadlock continues (Reuters Dec 3);
  grid story as written stays accurate.
- Reuters roundup: Eisenkot "back on track" (~11:00 UTC) is real
  but fluid with no outcome and duplicates Middle East politics;
  Seoul nuclear-status read-out and Big Tech encryption warning are
  thinner than the weakest grid story. ZONE4 stays: clean completed
  Dec 3 event (launched 08:00 UTC), adds games/tech + SE Asia breadth.
- ENTRY FROZEN AS RENDERED. Final re-verification 11:39 UTC:
  draw.py twice → identical hash cb16bff3...; main.ts twice →
  identical hash, matching entry.png; 1024×1024 RGB, 161,483 bytes.
  The re-render hash matches the 10:41 UTC render, so the visual
  check still stands.
- Builder does NOT create repo / bundle / submit — parent handles that.
