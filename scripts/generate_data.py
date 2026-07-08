"""Generate a realistic *dirty* retail sales dataset for the ETL pipeline.

The generated file (``data/raw/sales.csv``) deliberately contains the kinds of
data-quality problems seen in real production feeds: duplicates, missing and
blank values, invalid quantities/prices, mixed date formats, stray whitespace
and inconsistent capitalisation. The generator is seeded so the output is
reproducible (important for deterministic tests and CI).
"""

from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import pandas as pd

from config import RAW_CSV, ensure_directories, get_logger

logger = get_logger("generate")

SEED = 42
N_RECORDS = 1_000

# Reference data ------------------------------------------------------------ #
PRODUCTS: dict[str, str] = {
    "Laptop": "Electronics",
    "Smartphone": "Electronics",
    "Headphones": "Electronics",
    "Monitor": "Electronics",
    "Keyboard": "Electronics",
    "Office Chair": "Furniture",
    "Desk": "Furniture",
    "Bookshelf": "Furniture",
    "Coffee Maker": "Appliances",
    "Blender": "Appliances",
    "Microwave": "Appliances",
    "T-Shirt": "Apparel",
    "Jeans": "Apparel",
    "Sneakers": "Apparel",
    "Notebook": "Stationery",
    "Pen Set": "Stationery",
}

CITY_STATE: dict[str, str] = {
    "New York": "NY",
    "Los Angeles": "CA",
    "San Francisco": "CA",
    "Chicago": "IL",
    "Houston": "TX",
    "Dallas": "TX",
    "Phoenix": "AZ",
    "Seattle": "WA",
    "Boston": "MA",
    "Miami": "FL",
}

FIRST_NAMES = [
    "james", "mary", "john", "patricia", "robert", "jennifer", "michael",
    "linda", "william", "elizabeth", "david", "barbara", "richard", "susan",
]
LAST_NAMES = [
    "smith", "johnson", "williams", "brown", "jones", "garcia", "miller",
    "davis", "rodriguez", "martinez", "hernandez", "lopez", "wilson", "anderson",
]

STORES = ["Store-A", "Store-B", "Store-C", "Store-D", "Store-E"]
PAYMENT_METHODS = ["Credit Card", "Debit Card", "Cash", "PayPal", "Gift Card"]


def _random_customer_name(rng: random.Random) -> str:
    """Return a lower-case ``first last`` name (casing is normalised later)."""
    return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"


def _random_date(rng: random.Random) -> str:
    """Return an order date in one of several intentionally inconsistent formats."""
    year = 2024
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    fmt = rng.choice(["iso", "us", "dmon", "invalid"])
    if fmt == "iso":
        return f"{year}-{month:02d}-{day:02d}"
    if fmt == "us":
        return f"{month:02d}/{day:02d}/{year}"
    if fmt == "dmon":
        month_abbr = pd.Timestamp(year=year, month=month, day=day).strftime("%b")
        return f"{day:02d}-{month_abbr}-{year}"
    return rng.choice(["not-a-date", "2024/13/40", "", "31-02-2024"])


def _maybe_whitespace(rng: random.Random, value: str) -> str:
    """Occasionally wrap a value in stray leading/trailing whitespace."""
    if rng.random() < 0.15:
        return f"  {value}  "
    return value


def generate(path: Path = RAW_CSV, n_records: int = N_RECORDS) -> Path:
    """Generate the dirty sales dataset and write it to ``path``.

    Args:
        path: Destination CSV path.
        n_records: Number of base records to generate before duplicates.

    Returns:
        The path the dataset was written to.
    """
    ensure_directories()
    rng = random.Random(SEED)
    np.random.seed(SEED)

    rows: list[dict[str, object]] = []
    for i in range(1, n_records + 1):
        product = rng.choice(list(PRODUCTS.keys()))
        category = PRODUCTS[product]
        city = rng.choice(list(CITY_STATE.keys()))
        state = CITY_STATE[city]

        # Quantity: mostly valid, sometimes negative/zero/missing.
        quantity_roll = rng.random()
        if quantity_roll < 0.05:
            quantity: object = -rng.randint(1, 5)
        elif quantity_roll < 0.08:
            quantity = ""
        else:
            quantity = rng.randint(1, 10)

        # Unit price: mostly valid, sometimes negative/zero/missing.
        price_roll = rng.random()
        if price_roll < 0.05:
            unit_price: object = round(-rng.uniform(5, 500), 2)
        elif price_roll < 0.08:
            unit_price = ""
        else:
            unit_price = round(rng.uniform(5, 500), 2)

        # Customer name: mostly present, sometimes blank/missing.
        name_roll = rng.random()
        if name_roll < 0.06:
            customer_name: object = ""
        elif name_roll < 0.10:
            customer_name = "   "
        else:
            customer_name = _maybe_whitespace(rng, _random_customer_name(rng))
        # Randomly upper-case some names to simulate inconsistent casing.
        if isinstance(customer_name, str) and customer_name.strip() and rng.random() < 0.2:
            customer_name = customer_name.upper()

        rows.append(
            {
                "TransactionID": f"T{i:05d}",
                "CustomerID": f"C{rng.randint(1, 300):04d}",
                "CustomerName": customer_name,
                "Product": _maybe_whitespace(rng, product),
                "Category": category,
                "Quantity": quantity,
                "UnitPrice": unit_price,
                "Store": rng.choice(STORES),
                "City": _maybe_whitespace(rng, city),
                "State": state,
                "OrderDate": _random_date(rng),
                "PaymentMethod": rng.choice(PAYMENT_METHODS),
            }
        )

    df = pd.DataFrame(rows)

    # Inject duplicate rows (~4% of the dataset).
    n_dupes = int(n_records * 0.04)
    dupe_rows = df.sample(n=n_dupes, random_state=SEED)
    df = pd.concat([df, dupe_rows], ignore_index=True)
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)

    df.to_csv(path, index=False)
    logger.info("Generated dirty dataset with %d rows at %s", len(df), path)
    return path


if __name__ == "__main__":
    generate()
