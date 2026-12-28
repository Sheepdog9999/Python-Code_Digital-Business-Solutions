"""STEPS 1-3: clean the Groceries data, learn association rules, save the model.

Run:  python train_model.py

The idea: look at what thousands of members bought, find items that are often
bought by the same person, and store them as "IF bought A, THEN suggest B" rules.
"""
from pathlib import Path

import joblib         # saves Python objects to a file and loads them back
import pandas as pd   # works with tables of data
from mlxtend.frequent_patterns import association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder

# Build file paths from this script's own folder, so it runs on any laptop
FOLDER = Path(__file__).parent
DATA_FILE = FOLDER / "data" / "Groceries.xlsx"
MODEL_FILE = FOLDER / "mba_model.joblib"

# ---------------------------------------------------------------------------
# SETTINGS: the group can change these and must be able to justify them
# ---------------------------------------------------------------------------
# Support = share of all members who bought the items together.
# 2% of 3,898 members is about 78 people, so very rare combinations are ignored.
MIN_SUPPORT = 0.02

# Confidence = of the members who bought A, the share who also bought B.
MIN_CONFIDENCE = 0.30

# Lift = confidence divided by how common B is overall.
# Above 1 means A and B go together more often than chance would predict.
MIN_LIFT = 1.0

# At most 3 items per rule: up to 2 on the IF side and 1 on the THEN side.
MAX_ITEMS = 3


def load_and_clean(path=DATA_FILE):
    """Step 1a: read the file, tidy the item names, drop blanks and repeats."""
    raw = pd.read_excel(path)

    # Remove rows with a missing value (this file has none, but a new one might)
    df = raw.dropna().copy()

    # "cream cheese " and "cream cheese" would count as two products, so remove
    # extra spaces and use lowercase everywhere
    df["itemDescription"] = df["itemDescription"].str.strip().str.lower()

    # Remove rows where member, date and item are all the same (759 of them)
    df = df.drop_duplicates()
    print(f"Rows: {len(raw):,} before cleaning, {len(df):,} after")
    return df


def make_baskets(df):
    """Step 1b: one basket per member = every different item they ever bought.

    We don't use single shopping trips because they average only 2.5 items,
    which gave very few useful rules.
    """
    # groupby puts each member's rows together. set() removes repeats, because
    # we care whether they bought an item, not how many times.
    return [sorted(set(items)) for _, items in df.groupby("Member_number")["itemDescription"]]


def train(baskets):
    """Step 2: one-hot encode, find frequent itemsets, turn them into rules."""
    # One-hot encoding: one row per member, one column per product, and each
    # cell is True (bought it) or False (did not)
    encoder = TransactionEncoder()
    table = pd.DataFrame(encoder.fit_transform(baskets), columns=encoder.columns_)

    # FP-Growth finds every combination that meets the minimum support.
    # Apriori would find the same ones, but is usually slower.
    itemsets = fpgrowth(table, min_support=MIN_SUPPORT, use_colnames=True, max_len=MAX_ITEMS)

    # Turn combinations into IF -> THEN rules that meet the minimum confidence
    rules = association_rules(itemsets, metric="confidence", min_threshold=MIN_CONFIDENCE)

    # Keep rules with lift above 1 that suggest exactly one product
    rules = rules[(rules["lift"] > MIN_LIFT) & (rules["consequents"].map(len) == 1)]
    rules = rules.sort_values(["confidence", "lift"], ascending=False)

    # The "model" is a dictionary with two lists: the rules and the best sellers
    return {
        "rules": [
            {"if": set(r.antecedents), "then": next(iter(r.consequents)),
             "support": float(r.support), "confidence": float(r.confidence), "lift": float(r.lift)}
            for r in rules.itertuples()
        ],
        # The mean of a True/False column is the share of members who bought it.
        # This list is the backup when too few rules match a basket.
        "popular": list(table.mean().sort_values(ascending=False).index),
    }


# This part runs only when you start this file directly, not when another
# script (such as evaluate.py) imports its functions
if __name__ == "__main__":
    baskets = make_baskets(load_and_clean())
    print(f"Baskets (members): {len(baskets):,}")
    model = train(baskets)

    # Step 3: save the model, so recommend.py never has to retrain it
    joblib.dump(model, MODEL_FILE)
    print(f"Rules kept: {len(model['rules']):,}\nSaved model: {MODEL_FILE.name}")

    # Also save the rules as a CSV that opens in Excel
    top = pd.DataFrame(model["rules"])
    top["if"] = top["if"].map(lambda s: ", ".join(sorted(s)))
    top.to_csv(FOLDER / "rules.csv", index=False)
    print("\nTop 10 rules by lift:")
    print(top.nlargest(10, "lift").round(3).to_string(index=False))
