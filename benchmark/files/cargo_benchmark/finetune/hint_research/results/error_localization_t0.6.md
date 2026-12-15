# Error localization of model-written hints

Test split, 192 questions x 3 schemas per run. A step is right when its item F1 >= 0.6.


## B: one model: hint, then SQL

### How close the hint is to the gold hint

| | easy | moderate | hard | all |
|---|---:|---:|---:|---:|
| format complete | 100% | 100% | 100% | 100% |
| all needed tables named | 92% | 74% | 52% | 73% |
| output columns (F1) | 0.79 | 0.77 | 0.62 | 0.73 |
| step 1 Source (F1) | 0.92 | 0.78 | 0.53 | 0.74 |
| step 2 Joins (F1) | 0.94 | 0.76 | 0.55 | 0.75 |
| step 3 Filters (F1) | 0.74 | 0.61 | 0.45 | 0.60 |
| step 4 Grouping/aggregation (F1) | 0.77 | 0.75 | 0.42 | 0.65 |
| step 5 Ordering/limits (F1) | 0.85 | 0.86 | 0.82 | 0.84 |
| step 6 Traps (F1) | 0.26 | 0.22 | 0.12 | 0.20 |
| steps 1-5 all right | 55% | 35% | 6% | 32% |
| final SQL correct (EX) | 53% | 26% | 1% | 26% |

### First wrong step, and EX after it

| first wrong step | easy (share / EX) | moderate (share / EX) | hard (share / EX) | all (share / EX) |
|---|---:|---:|---:|---:|
| 1. Source | 8% / 0% | 22% / 26% | 49% / 0% | 27% / 7% |
| 2. Joins | 2% / 0% | 10% / 11% | 20% / 0% | 11% / 3% |
| 3. Filters | 24% / 15% | 24% / 9% | 12% / 0% | 20% / 10% |
| 4. Grouping/aggregation | 9% / 24% | 8% / 6% | 12% / 4% | 10% / 11% |
| 5. Ordering/limits | 2% / 0% | 1% / 0% | 1% / 0% | 1% / 0% |
| none (steps 1-5 right) | 55% / 85% | 35% / 46% | 6% / 0% | 32% / 66% |

## plan3: hint writer, then SQL writer

### How close the hint is to the gold hint

| | easy | moderate | hard | all |
|---|---:|---:|---:|---:|
| format complete | 100% | 100% | 100% | 100% |
| all needed tables named | 93% | 78% | 57% | 76% |
| output columns (F1) | 0.82 | 0.80 | 0.65 | 0.76 |
| step 1 Source (F1) | 0.93 | 0.80 | 0.50 | 0.74 |
| step 2 Joins (F1) | 0.93 | 0.76 | 0.60 | 0.77 |
| step 3 Filters (F1) | 0.79 | 0.65 | 0.48 | 0.64 |
| step 4 Grouping/aggregation (F1) | 0.80 | 0.78 | 0.41 | 0.66 |
| step 5 Ordering/limits (F1) | 0.92 | 0.85 | 0.84 | 0.87 |
| step 6 Traps (F1) | 0.12 | 0.24 | 0.12 | 0.16 |
| steps 1-5 all right | 62% | 43% | 3% | 36% |
| final SQL correct (EX) | 64% | 37% | 0% | 34% |

### First wrong step, and EX after it

| first wrong step | easy (share / EX) | moderate (share / EX) | hard (share / EX) | all (share / EX) |
|---|---:|---:|---:|---:|
| 1. Source | 7% / 0% | 20% / 24% | 55% / 0% | 27% / 6% |
| 2. Joins | 4% / 29% | 11% / 19% | 21% / 0% | 12% / 9% |
| 3. Filters | 18% / 29% | 21% / 12% | 8% / 0% | 16% / 16% |
| 4. Grouping/aggregation | 9% / 39% | 4% / 0% | 12% / 0% | 9% / 14% |
| 5. Ordering/limits | 0% / - | 1% / 0% | 1% / 0% | 0% / 0% |
| none (steps 1-5 right) | 62% / 87% | 43% / 64% | 3% / 0% | 36% / 76% |
