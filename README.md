# PriceLabs-style Airbnb data analysis practice

This beginner-friendly project uses real Airbnb-related data to practice common interview tasks: cleaning a CSV, grouping by time, detecting unusual values, visualizing relationships, and creating a simple forecast.

## Dataset used

The project uses the **Inside Airbnb Albany, New York dataset dated 16 June 2026**. The raw official downloads are stored in `data/raw/`:

- `reviews.csv.gz`: real review events and dates from July 2014 through June 2026
- `listings.csv.gz`: current listing price, property details, rating, availability, and estimated occupancy/revenue
- `calendar.csv.gz`: dated future availability supplied for reference
- `dataset.csv`: a reproducible merge with one row per review event

Source: [Inside Airbnb - Get the Data](https://insideairbnb.com/get-the-data/). The source page describes the files and states that the downloads use a Creative Commons Attribution 4.0 license.

### Important interpretation limit

The current Inside Airbnb calendar download does not contain nightly prices. This project therefore joins each real review date to the listing's **current 16 June 2026 snapshot price**. A change in average price over review time means the mix of currently priced listings represented by reviews changed. It does **not** prove that the same listing changed its price historically.

The review count is a useful activity proxy, but it is not the same as bookings or occupancy. The occupancy and revenue fields are current trailing-365-day estimates. The notebooks repeat this limitation where it matters so that conclusions remain honest.

## Project structure

```text
pricelabs-practice/
├── data/
│   ├── raw/
│   │   ├── dataset.csv
│   │   ├── calendar.csv.gz
│   │   ├── listings.csv.gz
│   │   └── reviews.csv.gz
│   └── processed/
│       └── cleaned_data.csv
├── 00_prepare_dataset.py
├── 01_data_cleaning.ipynb
├── 02_yearly_trends.ipynb
├── 03_monthly_seasonality.ipynb
├── 04_outlier_detection.ipynb
├── 05_anomaly_detection.ipynb
├── 06_visualization.ipynb
├── 07_correlation_analysis.ipynb
├── 08_forecasting.ipynb
├── outputs/
│   ├── figures/
│   └── tables/
├── requirements.txt
└── README.md
```

## Install and run

Open a terminal in this folder and create an optional virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The downloaded source files and `dataset.csv` are already included. To rebuild the merged CSV:

```powershell
python 00_prepare_dataset.py
```

Open the notebooks in VS Code and run them in number order. Notebook 01 creates `data/processed/cleaned_data.csv`; notebooks 02-08 reuse it. Every requested chart is also saved in `outputs/figures/`, and useful summary tables are saved in `outputs/tables/`.

## How the code is explained

Every executable notebook cell now has a detailed explanation immediately above it. Read that explanation before running the code. Each explanation answers four questions:

1. **Target:** What result the code is trying to produce.
2. **Why this is needed:** Why the step matters in an analysis or interview.
3. **What it does to the data:** Whether it reads, filters, deduplicates, groups, reshapes, derives columns, models, plots, or saves data.
4. **What to inspect:** Which output, assumption, or limitation you should discuss.

The explanations distinguish temporary summary DataFrames from permanent file changes. They also call out the row grain before aggregation, such as one review event, one listing, one listing-month, or one listing-year. This is important because using the wrong grain can overweight frequently reviewed properties.

The `00_prepare_dataset.py` script contains the same level of documentation in its module docstring and inline comments. Start there if you want to understand how the two official source files become `dataset.csv`.

No separate explanation document is required. Each notebook contains its own beginner Python-symbol guide plus a command-by-command explanation immediately before every executable cell.

To execute a notebook from the terminal:

```powershell
jupyter nbconvert --to notebook --execute 01_data_cleaning.ipynb --inplace
```

Replace the filename to run the next notebook.

## What each notebook teaches

| Notebook | Main lessons |
| --- | --- |
| `01_data_cleaning.ipynb` | `head`, `shape`, `info`, `describe`, missing values, duplicates, currency cleaning, datetime conversion, and derived time columns |
| `02_yearly_trends.ipynb` | `groupby`, mean versus median, YoY percentage change, partial-year caution, and printed insights |
| `03_monthly_seasonality.ipynb` | month ordering, seasonal comparison, activity proxy, line charts, and a year-month heatmap |
| `04_outlier_detection.ipynb` | Q1, Q3, IQR bounds, outlier flags, boxplots, and why unusual prices may be legitimate |
| `05_anomaly_detection.ipynb` | monthly aggregation, rolling mean, rolling standard deviation, thresholds, and incomplete-period checks |
| `06_visualization.ipynb` | six clear charts covering time, yearly/monthly groups, weekday/weekend, occupancy, and a heatmap |
| `07_correlation_analysis.ipynb` | correlation matrices, heatmaps, scatter plots, and correlation versus causation |
| `08_forecasting.ipynb` | chronological train/test split, naive baseline, ARIMA, MAE, RMSE, six-month forecast, and uncertainty intervals |

## A few results from this dataset

These values come from the executed notebooks and should be interpreted with the snapshot-price limitation above:

- Among complete years, 2025 has the most review events: 5,983.
- Listings represented by reviews in 2022 have the highest average current snapshot price: about $210.80.
- July has the highest average current snapshot price across calendar months: about $198.64.
- The ARIMA test MAE is about $6.77 and RMSE is about $8.36, compared with baseline MAE of $8.32 and RMSE of $10.06.
- The six-month ARIMA point forecast stays near $194.43-$194.70, while its wide interval correctly shows substantial uncertainty.

Do not memorize these numbers alone. In an interview, explain the grain of the data, what each metric represents, and the limitation that prevents a historical-price claim.

## Interview concepts to remember

### Pandas GroupBy

`groupby` splits rows into groups, applies an aggregation such as mean or count, and combines the result. Always state the row grain before grouping so you do not accidentally count the same listing many times.

### DateTime

Convert text with `pd.to_datetime` before sorting, resampling, or creating year, month, and weekday columns. Invalid dates can become `NaT` with `errors="coerce"`.

### YoY growth

Year-over-year growth compares a value with the previous year:

```python
yearly["yoy_pct"] = yearly["value"].pct_change() * 100
```

Do not compare a partial year with a complete year without a warning.

### Seasonality

Seasonality is a pattern that repeats at a regular calendar frequency. Compare the same month across several years and check whether the pattern is reasonably consistent.

### IQR and outliers

`IQR = Q3 - Q1`. The common bounds are `Q1 - 1.5 * IQR` and `Q3 + 1.5 * IQR`. A flag means unusual, not necessarily wrong.

### Rolling statistics and anomaly detection

A rolling mean and rolling standard deviation describe recent behavior. Values beyond a band such as mean plus or minus two standard deviations can be flagged for investigation. Check partial periods, data outages, and known events before calling a flag a real anomaly.

### Correlation

Correlation ranges from -1 to 1 and describes linear association. It does not prove causation. Confounding variables such as property size and location can affect both price and revenue.

### Time-series train/test split

Train on earlier observations and test on later observations. A random split leaks future information and does not match how a real forecast is used.

### ARIMA

ARIMA combines past values, differencing, and past forecast errors. It is useful as an interpretable statistical baseline, but the order should normally be validated rather than chosen once without comparison.

### MAE and RMSE

MAE is the average absolute error in the original unit. RMSE penalizes large errors more strongly. Lower is better when models are tested on the same period and target.

### Forecasting

A point forecast is not a guarantee. Show an uncertainty interval, compare against a simple baseline, and explain which future market changes the historical data cannot know.

