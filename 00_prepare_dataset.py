"""Build the single CSV used by the learning notebooks.

TARGET
------
Create ``data/raw/dataset.csv`` with one row per real Airbnb review event.
Each review row is enriched with the matching property's current listing
details, including price, room type, rating, availability, estimated occupied
nights, and estimated revenue.

WHY THIS IS NEEDED
------------------
The Inside Airbnb download stores review history and listing details in two
separate files. Review history supplies the multi-year date column, while the
listing file supplies the variables needed for pricing and revenue analysis.
The notebooks need both types of information in one easy-to-load CSV.

WHAT THIS DOES TO THE DATA
--------------------------
The script performs a many-reviews-to-one-listing left join. It does not
invent observations or change source values. A listing's 2026 snapshot fields
are repeated for each of its review events. This means the review date is
historical, but price, rating, occupancy, and revenue are current snapshot
values. The notebooks explicitly preserve this interpretation limitation.

Run this script once before notebook 01 if ``dataset.csv`` needs rebuilding.
"""

# Path creates operating-system-safe file paths instead of hard-coded strings.
from pathlib import Path

# Pandas reads the compressed CSV files, selects columns, joins tables, and
# writes the final CSV. No other data-processing library is required here.
import pandas as pd


# Keeping all path settings together makes the input and output locations easy
# to change. The .csv.gz files remain compressed; pandas reads them directly.
RAW_DIR = Path("data/raw")
REVIEWS_FILE = RAW_DIR / "reviews.csv.gz"
LISTINGS_FILE = RAW_DIR / "listings.csv.gz"
OUTPUT_FILE = RAW_DIR / "dataset.csv"


# TARGET: load the event-level table that supplies the real historical dates.
# Each row represents one review, so a listing can appear many times.
reviews = pd.read_csv(REVIEWS_FILE)

# TARGET: keep only fields used later. Selecting columns reduces memory use and
# prevents the learning dataset from being filled with unrelated metadata.
listing_columns = [
    "id",
    "price",
    "neighbourhood_cleansed",
    "property_type",
    "room_type",
    "accommodates",
    "bedrooms",
    "beds",
    "availability_365",
    "number_of_reviews",
    "reviews_per_month",
    "review_scores_rating",
    "estimated_occupancy_l365d",
    "estimated_revenue_l365d",
]
# Each row in this table represents one current listing snapshot.
listings = pd.read_csv(LISTINGS_FILE, usecols=listing_columns)

# The listing table calls its key "id" while the reviews table calls the same
# key "listing_id". Renaming makes the relationship explicit before joining.
listings = listings.rename(columns={"id": "listing_id"})

# "id" in the reviews file identifies a review, not a listing. Renaming it
# prevents the two different identifier types from being confused later.
reviews = reviews.rename(columns={"id": "review_id"})

# A left join keeps every review event. validate="many_to_one" is a safety
# check: many reviews may match one listing, but duplicate listing keys would
# raise an error instead of silently multiplying the data.
dataset = reviews[["listing_id", "review_id", "date"]].merge(
    listings,
    on="listing_id",
    how="left",
    validate="many_to_one",
)

# This column records when the listing attributes were captured. It is vital
# because the review date and the listing snapshot date mean different things.
dataset["snapshot_date"] = "2026-06-16"

# Save without a pandas row-number column because review_id already identifies
# observations. This file becomes notebook 01's raw learning input.
dataset.to_csv(OUTPUT_FILE, index=False)

# These checks confirm the file location, row count, column count, and date
# coverage. They do not alter the data.
print(f"Created {OUTPUT_FILE}")
print(f"Rows: {len(dataset):,}; columns: {dataset.shape[1]}")
print(f"Review dates: {dataset['date'].min()} to {dataset['date'].max()}")

