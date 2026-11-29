# PROGRESS — news-image-20261129, variant 1

## Build log

- 2026-11-29 ~18:40 WIB — Quota checked: entries_made 0, day cap 6 left,
  can_submit true. RULES.txt read in full.
- 2026-11-29 ~18:45 WIB — News research (browser search, news vertical):
  6 search rounds, ~40 candidate stories, every date verified against
  its source. Dropped by the date check: Macy's 100th parade (28 Nov),
  France recession (27 Nov), Kenya Shakahola verdict (27 Nov), CPTPP
  talks (28 Nov), Palestinian-election call (28 Nov), Italy-Ukraine
  Libya row (28 Nov), Saab radar order (28 Nov), Ukraine oil strikes
  (night of 28 Nov). Kept as 29 Nov reports: Myanmar strikes (first
  reported 29 Nov), Kunar toll update (10 dead, 29 Nov).
- 2026-11-29 ~19:00 WIB — `main.py` written fresh (pure stdlib: own PNG
  encoder, own 5x7 bitmap font, own drawing primitives). 41 stories,
  10 regions, world map with 10 numbered pins, UTC timeline, footer
  date-check audit. Lead: Spain votes.
- Tests: determinism 3x, clean-room 1x, visual 3 rounds, gate 1x
  (see results below).

## Test results

- Determinism 3x: PASS — 3 renders, identical sha256
  `112e202f18b39be215aab638797b98ad38fc26be09826de2bad3c6c78fcd70d2`
- Clean-room 1x: PASS — main.py copied alone to an empty dir, same sha256
- Visual 3 rounds: PASS — round 1 found lead-body overflow (wrap 47 too
  wide for 12 px/char) + titles flush to block edge; round 2 fixed wrap
  widths (lead 43, titles 14, footer 164) and found 2 titles wrapping to
  4 lines (Netanyahu, Argentina) via programmatic wrap check; round 3
  full-poster review: all 41 stories inside their boxes, no overflow,
  no overlap, map dots legible, footer audit complete.
- Gate 1x: PASS — 31,858 bytes (<= 1,048,576), 1024x1024, valid PNG magic
