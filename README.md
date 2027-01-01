# Tracklogs

ForeFlight tracklogs, sorted by year in `tracklogs/<year>/`.

## 2026

28 flights, January 18, 2026 to December 27, 2026.

![2026 tracklogs](output-2026.png)

## 2025

30 flights, March 22, 2025 to November 1, 2025. Missing airports before March:

* APC (Napa County)
* EDU (University)
* MRY (Monterey Regional)
* SNS (Salinas Municipal)
* 1Q4 (New Jerusalem)

![2025 tracklogs](output-2025.png)

## Adding tracklogs

Download CSVs from ForeFlight into `tracklogs/`, then run:

```
pip install pandas plotly kaleido
python make_yearly_maps.py
```

This moves each file into its year's folder and redraws the maps.
