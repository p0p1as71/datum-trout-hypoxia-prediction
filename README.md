# DATUM LAB — Early prediction of low dissolved oxygen in rainbow trout aquaculture (L03)

**Zenodo · v0.2.3** [10.5281/zenodo.25421573](https://doi.org/10.5281/zenodo.25421573)

## Illustrated preprint v0.2.3 · 2026-12-18

[English PDF](manuscript/DATUM_L03_Article_EN_v0.2.3.pdf) · [PDF español](manuscript/DATUM_L03_Article_ES_v0.2.3.pdf) · [Suplemento / Supplement](manuscript/DATUM_L03_Supplement_ES_EN_v0.2.3.pdf)

Separate language editions. Exploratory, without field validation or peer review. Earlier editions below.

[Castellano](README.es.md)

**Author:** Ricardo Rubio Albacete · DATUM LAB · [ORCID](https://orcid.org/0009-0000-2425-584X)

## Exploratory preprint v0.2.1 — 2026-12-17

[Bilingual PDF](manuscript/DATUM_L03_Preprint_ES_EN_v0.2.1.pdf) · [Source manuscript](manuscript/DATUM_L03_Preprint_ES_EN_v0.2.1.md) · [Rights and release](publication/RIGHTS_AND_RELEASE.md) · [SHA-256 manifest](publication/PUBLICATION_MANIFEST.json).

Author authorized dissemination as an exploratory preprint on 2026-12-17. Not peer-reviewed or field-validated; not an operational recommendation. Original text CC BY 4.0; code MIT; third-party data retain their rights.

## Historical editorial candidate v0.2 (2026-12-17)

[Revised bilingual manuscript](manuscript/DATUM_L03_Candidate_ES_EN_v0.2.md) · [Critical review](review/REVIEW_ES_EN.md) · [Audit manifest](review/REVIEW_MANIFEST.json).

Post-hoc continuous 24h history sensitivity: 7/7 eligible of 16 observed downward crossings at 6h, 189 unmatched groups, 71 negative predictions. No alarm policy or trout validation. Earlier pilot and external experiment outputs remain unchanged; this candidate supersedes prior editorial interpretations, not the frozen evidence. Historical candidate, superseded by v0.2.1 above.

## Research question and preliminary findings

Compare persistence, linear trend and direct ordinary least squares (OLS) forecasts at 1, 3 and 6 h. L03-E01 **synthetic** pilot: 60 training series and 90 independent test series, seven days each with 15-min sampling; simulated gradual, abrupt and clean conditions. Trend detected all eligible gradual events under the synthetic generator; no model anticipated eligible abrupt events. These are not field results. See [synthetic summary](pilot/L03_summary.csv).

## External exploratory exercise (Royer E02)

696 hourly observations, July 2019, split chronologically: first 417 train, remaining 279 test. Models use past and current outlet observations only; training targets end before the split. OLS uses lags 0,1,2,3,6,12,24 h plus daily sine/cosine. The relative low-DO threshold, 8.888 mg/L, is the 5th percentile of training observations; no recorded observation was below the separate illustrative 6 mg/L threshold.

| Horizon | Method | MAE | RMSE | Detected / eligible | Mean lead (h) | False alert groups |
|---|---|---:|---:|---:|---:|---:|
| 1 h | Persistence | 0.515 | 0.755 | 0/30 | — | 0 |
| 1 h | Trend | 0.839 | 1.225 | 4/30 | 1.000 | 23 |
| 1 h | OLS | 0.514 | 0.707 | 0/30 | — | 5 |
| 3 h | Persistence | 0.723 | 0.953 | 0/29 | — | 0 |
| 3 h | Trend | 1.871 | 2.747 | 18/29 | 2.056 | 22 |
| 3 h | OLS | 0.703 | 0.913 | 2/29 | 2.000 | 3 |
| 6 h | Persistence | 0.867 | 1.120 | 0/29 | — | 0 |
| 6 h | Trend | 3.467 | 4.996 | 27/29 | 4.667 | 16 |
| 6 h | OLS | 0.828 | 1.054 | 8/29 | 2.625 | 2 |

Threshold 8.888 mg/L; errors in mg/L; six-hour exposure 1.625 weeks (trend ~9.85 and OLS ~1.23 false groups/week). An alarm requires current value >= threshold and forecast < threshold; persistence cannot trigger a pre-crossing alarm by construction. A false group is a contiguous alarm group with no actual downward crossing in any constituent origin's horizon. Event denominators differ by horizon because complete pre-event forecast windows are required. The exposure is short; no uncertainty intervals or external test within E02, and no biological hypoxia labels. At 6 mg/L recall is undefined, not zero. Neither model is accepted for operational deployment. These pilot results suggest a tradeoff between numerical accuracy and detection sensitivity, not a selected alarm policy.

## Royer dataset: reproduction

For new runs, use the [portable variant](royer/royer_exploratory_portable.py) with required `--source` and `--output-root`. Historical script preserved for traceability; portable variant has not been rerun with the original ZIP.

Obtain the original ZIP from Edouard Royer (2022), *Royer & Pastres, Kalman Filter applied to Oxygen estimation in Land-based Aquaculture*, Zenodo v1: [10.5281/zenodo.7309038](https://doi.org/10.5281/zenodo.7309038) (published MD5 `f7571e6edc47bb8421205ce2161b0f20`; CC BY 4.0 as recorded in original provenance). Related paper [10.1007/s10499-022-01028-w](https://doi.org/10.1007/s10499-022-01028-w). The original ZIP, paired rows and individual forecasts are not redistributed here. The included summary is a DATUM LAB derivative, not the authors' original results.

Run in an environment with NumPy, pandas, pyarrow and DuckDB (normal Python, not optimized mode):

```bash
python royer/royer_exploratory_v02.py --source /path/to/royer.zip --output-root /path/to/existing-output-directory
python royer/audit_royer.py /path/to/generated-run-directory --code royer/royer_exploratory_v02.py
```

The exact v0.2 source code, including its legacy defaults, is preserved to match its recorded SHA-256; always specify paths explicitly. See [original execution evidence](royer/evidence.json), [independent CSV audit](royer/audit_royer.json) and [18 aggregate cases](royer/summary.csv). Original run on 2026-12-16 reported Arrow roundtrip and DuckDB bidirectional equality; independent review on 2026-12-17 verified all six CSV/Parquet file hashes and recalculated every prediction and metric from supplied CSVs (maximum prediction difference 4.88e-11 mg/L). Original ZIP not supplied to this review, Parquet not independently decoded here; original runtime package versions not in evidence; no claim of external reproducibility.

## Additional external exploratory exercise (Tilapia E03)

Independent source from freshwater tilapia aquaculture (Al-Khaldi et al., 2026, DOI 10.3390/s26134242). Training data were restricted to timestamps strictly preceding validation; 6,359 offline rows were excluded at this boundary. There were 17 valid five-minute aggregates below 6 mg/L. At 6 h, trend detected 7/7 eligible episodes with 228 false groups; persistence and OLS detected 0/7 with zero false groups. These are concentration crossings, not biological hypoxia labels or trout validation. See [bilingual report](tilapia/REPORT_ES_EN.md), [protocol](tilapia/PROTOCOL_L03_E03_ES_EN.md), [summary](tilapia/results/summary.csv), [evidence](tilapia/results/evidence.json) and [independent verification](tilapia/verification.json).

## Reproduction and evidence

The frozen [joint synthetic pilot protocol](pilot/PROTOCOL_ES_EN.md), [sources](pilot/SOURCES_ES_EN.md), [code](pilot/run.py), and [execution manifest](pilot/evidence.json) are preserved. Run all three synthetic pilots together with `python pilot/run.py --output-root <existing-directory>` in an environment with NumPy, pandas and matplotlib. Arrow/DuckDB are used only if available. The original run reported deterministic repeat; hashes of all nine CSV tables and six figures were independently matched on 2026-12-17. This draft contains only the relevant summary/scenario tables; other artifacts can be regenerated; the full original archive remains in DATUM LAB. No employer data are used.

## Scientific status

Exploratory research only. No scientific acceptance, operational threshold, deployment or independent field validation is claimed. Release authorization applies only to the v0.2.1 exploratory preprint. Third-party sources retain their respective rights. Original software is covered by the repository MIT license.

[L01 — Biometric sampling](https://github.com/p0p1as71/datum-trout-biometric-sampling) · [L01 preprint](https://doi.org/10.5281/zenodo.25167461)
