"""All adjustable settings in one place. 'PROPOSED' values still need instructor approval."""
BENCHMARK_YEARS = [2014, 2017, 2020, 2023, 2025]
FIRST_YEAR, LAST_YEAR = 2014, 2025
RTL_EFFECTIVE = "2019-03-05"          # RA 11203 took effect

# Regions before the 2024 Negros Island Region, used only to check whether flags change
PREVIOUS_REGION = {"negros occidental": "REGION VI (WESTERN VISAYAS)",
                   "negros oriental": "REGION VII (CENTRAL VISAYAS)",
                   "siquijor": "REGION VII (CENTRAL VISAYAS)"}

CROPTYPE = "palay"                    # total palay only; subtypes would double count
PRICE_VARIETY = "other variety"       # 'Fancy' is excluded

SEED = 42
BOOTSTRAP_REPS = 1000
ZERO_RUN_MISSING = 8                  # PROPOSED: this many zero quarters in a row = not reported
MIN_HISTORY = 5                       # PROPOSED: past year-on-year changes needed to impute
MIN_PROVINCES_CORR = 5                # PROPOSED
MIN_PROVINCES_FLAG = 3                # PROPOSED
PERSISTENT_YEARS = 3                  # PROPOSED: flagged in at least 3 of 5 benchmark years
MAX_BACKTEST_ERROR = 10.0           # PROPOSED: median % error that triggers a warning
OUTLIER_Z = 3.5                       # modified z-score (median / MAD)
TRAIN_YEARS = range(2015, 2023)
TEST_YEARS = range(2023, 2026)
