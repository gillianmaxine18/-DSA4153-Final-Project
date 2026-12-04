# Palay Production vs Farmgate Price Divergence (Luzon, 2014-2025)
Study Group 2 | DSA4153 Final Project | Week 8 Check-in 1 (initial inspection)

Members: Gillian Maxine Estilloso, Hans Adrian Laudato, Kaycelyn Tigas, Giana Elisha Tuplano

## Run it
```
pip install -r requirements.txt
python inspection_script.py
```
Works from any folder; all paths are relative. Raw CSVs in `data/` are only read, never changed
(the script checks this with a SHA-256 fingerprint).

## Structure
| File | Task | Programmer | What it does |
|---|---|---|---|
| `src/common.py` | shared | all | paths, constants, PSA CSV reader, province/region tagging |
| `src/task1_production_loader.py` | 1 | Gillian Maxine Estilloso | load + profile production; verify Regions I-III and benchmark years |
| `src/task2_price_loader.py` | 2 | Hans Adrian Laudato | load + profile prices; inspect commodities; select Other Variety |
| `src/task3_quality_profiling.py` | 3 | Kaycelyn Tigas | missing values, Batanes, Bulacan 2025, key match, match rate |
| `inspection_script.py` | 4 | Giana Elisha Tuplano | runs everything; variable-to-question map; integrity check |
| `sample_output.txt` | - | - | captured console output of one successful run |

Each task module can also be run alone, e.g. `python src/task1_production_loader.py`.

## Data notes
- PSA PxWeb exports: title line + blank line, then `;`-separated; `..` = missing (read as NaN, never 0).
- Production: 19 rows (3 regions + 16 provinces) x 48 quarters (2014-2025).
- Prices: 38 rows (19 places x 2 varieties) x 144 months.

## Suggested commit order
1. `data/`, `.gitignore`, `requirements.txt`
2. `src/common.py` + `src/task1_production_loader.py`
3. `src/task2_price_loader.py`
4. `src/task3_quality_profiling.py`
5. `inspection_script.py`, `README.md`, `sample_output.txt`
