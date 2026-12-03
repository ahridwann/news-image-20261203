# news-image-20261203 — STATUS (FINAL, 3 Dec 2026 11:39 UTC / 18:39 WIB)

- Competition: news-image-20261203 — "Sum up 3 December's world news in one image"
- Entries close: 5 Dec 2026 00:00:00Z (5 Dec 07:00 WIB). Pot $100, top 50.
- Judge: z-ai/glm-5.3-flash, pairwise blind. Force_Last, max 10/day, 20 total.
- Build session started 3 Dec ~08:00 WIB, after competition opening
  2026-12-03T00:00:00Z.
- Kit: ~/workspace/makefun/news-image-20261203/kit/news-image-20261203-kit/
  (bundle_sha256 9c1224759e53f380e221612b6ec7050238e6e4e093690eb5518accd8c8c3c733)

## FINAL — entry frozen at 11:39 UTC, before the 12:00 UTC (19:00 WIB) research cut-off

- entry.png: 161,483 bytes, 1024×1024 RGB PNG, sha256
  cb16bff3b7f09edae424c428109a1e6817bc3ee1da1d43d6c9676ddf15a12971
- Content: 24 verified stories (each ≥2 sources, one primary), 3 heroes
  (Hore VC / Ukraine 918-drone wave / Rajya Sabha), 6 numbers (918 /
  177–65 / 3,915 / 91.3% / 49m / $74m), 8 pins placed / 0 dropped
  (MOSCOW, DELHI, NEPAL, SEOUL, TOKYO, RIYADH, CANBERRA, LUGANO),
  7-item UTC timeline (00:35, 03:15, 04:53, 06:36, 08:00, 08:50, 09:16).
- Determinism: draw.py twice byte-identical; main.ts twice, outputs
  hash-identical to entry.png (re-verified at freeze, hash unchanged
  since the 10:41 UTC render). Visual check clean (full + crops +
  300px thumbnail) — no clipping, no overlap, footer present.
- Final sweep 11:38–11:45 UTC found no swap-in: Kim arrival still
  unconfirmed, OSCE chair still deadlocked, Eisenkot/Seoul/encryption
  items weaker than the weakest grid story. Entry frozen as rendered.
- ~100 date-trap stories dropped (see stories.json dropped_date +
  RESEARCH.md) — every lead date-checked against a primary outlet.

## Repo (files in workdir — parent creates the repo)

- Files ready: PREP.md, RESEARCH.md, BUILD-NOTES.md, STATUS.md,
  draw.py, main.ts, stories.json, entry.png.
- DO NOT CREATE THE REPO, DO NOT SUBMIT — parent handles verification,
  repo creation, bundling, kit check 14/14, and submit before
  5 Dec 07:00 WIB.
