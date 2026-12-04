# Dev scores (public examples)

`main.py` + `model.json` on the kit's 13 public examples, scored with
`examples/reference/checker/pack/main.ts`:

| case | score | bar | result |
|------|-------|-----|--------|
| ex1  | 1.0000 | 1.0 | pass |
| p01  | 0.7654 | 0.4 | pass |
| p02  | 0.5531 | 0.4 | pass |
| p03  | 1.0000 | 0.4 | pass |
| p04  | 1.0000 | 0.4 | pass |
| p05  | 0.8688 | 0.4 | pass |
| p06  | 0.8105 | 0.4 | pass |
| p07  | 1.0000 | 0.4 | pass |
| p08  | 1.0000 | 0.4 | pass |
| p09  | 1.0000 | 0.4 | pass |
| p10  | 0.0000 | 0.4 | fail (no breakout week, picks returned) |
| p11  | 0.0000 | 0.4 | fail (same) |
| p12  | 0.0000 | 0.4 | fail (same) |

10 of 13 pass. The three failures are weeks where nothing broke out: their platform drift
looks like the quietest kind of week, so the program still shortlists and scores zero there.
Leave-one-week-out validation on the twelve practice snapshots put the ranker at ~0.33 mean
score, above the 0.19 of the plain projected-visits rule.
