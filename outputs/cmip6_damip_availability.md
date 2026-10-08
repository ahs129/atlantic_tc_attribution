# CMIP6 DAMIP availability survey (2026-10-07)

Monthly `ts` (Amon) member counts. Each count is the larger of what the DKRZ ESGF index (distributed search) and the ORNL ESGF-1.5 bridge report; the Pangeo cloud catalogs hold a subset of the hist-* runs and none of the ssp245-* extensions. "hist ends" is the last year of the hist-* runs (DAMIP asks for 2020, but some groups stopped at 2014 and continue the ssp245-* runs from 2015).

| Model | hist-aer | hist-GHG | hist-nat | hist ends | ssp245-aer | ssp245-GHG | ssp245-nat | Usable span |
|---|---|---|---|---|---|---|---|---|
| **CanESM5** | 30 | 50 | 50 | 2020 | 10 | 10 | 10 | **1950–2025** |
| **GISS-E2-1-G** | 45 | 45 | 25 | 2014 | 10 | 10 | 10 | **1950–2025** |
| **MIROC6** | 10 | 50 | 50 | 2020 | 10 | 50 | 50 | **1950–2025** |
| CESM2 | 2 | 3 | 3 | 2014 | 5 | 2 | 3 | 1950–2025, but <3 members in hist-aer and ssp245-GHG |
| IPSL-CM6A-LR | 10 | 10 | 10 | 2020 | 0 | 9 | 10 | 1950–2020 (no ssp245-aer) |
| NorESM2-LM | 3 | 3 | 3 | 2020 | 1 | 1 | 1 | 1950–2020 (1-member extensions) |
| HadGEM3-GC31-LL | 55 | 55 | 60 | 2020 | 0 | 1 | 0 | 1950–2020 |
| CNRM-CM6-1 | 10 | 10 | 10 | 2020 | 0 | 0 | 0 | 1950–2020 |
| MRI-ESM2-0 | 5 | 5 | 5 | 2020 | 0 | 0 | 0 | 1950–2020 |
| E3SM-2-0 | 5 | 5 | 5 | ? | 0 | 0 | 0 | ≤2020; no `sftlf` published |
| ACCESS-CM2 | 3 | 3 | 3 | 2020 | 0 | 0 | 0 | 1950–2020 |
| ACCESS-ESM1-5 | 3 | 3 | 3 | 2020 | 0 | 0 | 0 | 1950–2020 |
| BCC-CSM2-MR | 3 | 3 | 3 | 2020 | 0 | 0 | 0 | 1950–2020 |
| FGOALS-g3 | 3 | 3 | 3 | 2020 | 0 | 0 | 0 | 1950–2020 |
| MPI-ESM1-2-LR | 30 | 30 | 30 | 2014 | 0 | 0 | 0 | 1950–2014 only |

Not usable: CMCC-CM2-SR5 (no hist-nat), GFDL-ESM4 (1 member of hist-aer/GHG), GFDL-CM4 (no hist-aer/GHG), E3SM-1-0 (hist-GHG only).

Notes
- All-forcing `historical` + `ssp245` runs (for the consistency check) are widely available for every model above.
- Extension members must be continuations of the matching hist-* members; this is checked when the data are processed.
- Member counts are of ESGF-published datasets; a few may turn out to be incomplete or retracted when downloaded.
