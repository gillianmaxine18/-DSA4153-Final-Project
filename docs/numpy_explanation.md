## NumPy in the imputation step (`palay/validation.py`)

When a province-quarter price or production value is missing, we estimate it
from that province's own history of year-on-year changes in the same quarter,
and report a plausible range.

**`history_pool`** collects the observed changes `now / before - 1` for the same
quarter across earlier years and returns them as a 1-D NumPy array (`pool`). Years
where either value is missing, or the earlier value is not positive, are skipped.

**`bootstrap_median`** then uses three array operations:
1. `rng.choice(pool, size=(reps, len(pool)), replace=True)` resamples the pool with
   replacement 1,000 times at once. The result is a 1,000 x n matrix: each row is
   one resampled set of n changes.
2. `.mean(axis=1)` averages each row, giving a 1-D array of 1,000 bootstrap means.
3. `np.median` and `np.percentile(..., 2.5 / 97.5)` summarise those means as a
   central estimate and a 95% range.

`impute` multiplies the previous year's value by `1 + [mid, low, high]` in a single
vectorised step to get the estimate and its lower/upper bounds. A fixed seed
(`SEED = 42`) makes the result reproducible. A cell is only imputed if the pool
has at least `MIN_HISTORY` (5) changes and last year's value was observed.

**Hand check.** For a province with Q1 prices 20, 22, 22, 24.2, 24.2, 26.62 (2014-2019)
and 2020 missing, the changes are [0.10, 0, 0.10, 0, 0.10] with mean 0.06. The
bootstrap means can only be 0, 0.02, ..., 0.10; from the binomial distribution of
draws, their median is 0.06, the 2.5th percentile is 0.02 and the 97.5th is 0.10.
So the expected imputation is 26.62 x 1.06 = 28.2172 with range 27.1524 to 29.2820.
`impute` returned the same values (28.2172, 27.1524, 29.2820), and the resample matrix
had shape (1000, 5), as expected.

**Limitation.** The range describes uncertainty in the *average* change (a bootstrap
of the mean), not the spread of a single quarter, so it is narrower than a prediction
interval for one actual value.