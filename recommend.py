"""STEP 4: load the saved model and recommend 2 products for a new basket.

Run:  python recommend.py "yogurt, sausage"
      python recommend.py "yogurt, sausage" --rank lift
"""
import argparse                        # reads what you type after the file name
from difflib import get_close_matches  # finds similar spellings
from pathlib import Path

import joblib

MODEL_FILE = Path(__file__).parent / "mba_model.joblib"


def recommend(model, basket, n=2, rank="confidence"):
    """Return n (product, reason) pairs that are not already in the basket."""
    basket = set(basket)

    # Find the rules that apply to this basket:
    #   r["if"] <= basket          every IF item is in the basket (subset test)
    #   r["then"] not in basket    don't suggest something they already have
    matches = [r for r in model["rules"] if r["if"] <= basket and r["then"] not in basket]

    # Put the strongest rules first
    matches.sort(key=lambda r: r[rank], reverse=True)

    # Take the first n DIFFERENT products (several rules can suggest the same one)
    picks = {}
    for r in matches:
        if len(picks) == n:
            break
        if r["then"] not in picks:
            picks[r["then"]] = (f"rule: {' + '.join(sorted(r['if']))} -> {r['then']} "
                                f"(confidence {r['confidence']:.0%}, lift {r['lift']:.2f})")

    # Fallback: if too few rules matched, fill the gap with best sellers,
    # so the tool always gives n suggestions
    for item in model["popular"]:
        if len(picks) == n:
            break
        if item not in basket and item not in picks:
            picks[item] = "fallback: best seller, no matching rule"
    return list(picks.items())


if __name__ == "__main__":
    # Read the basket and the optional --rank setting from the command line
    parser = argparse.ArgumentParser()
    parser.add_argument("basket", nargs="?", help='items separated by commas, e.g. "yogurt, sausage"')
    parser.add_argument("--rank", choices=["confidence", "lift"], default="confidence")
    args = parser.parse_args()

    # Load the saved model: no training happens here
    model = joblib.load(MODEL_FILE)

    # Split the text at the commas and tidy it the same way as the training data
    text = args.basket if args.basket is not None else input("Basket items, separated by commas: ")
    items = [i.strip().lower() for i in text.split(",") if i.strip()]

    # Ignore items the model has never seen, and suggest similar names
    known = set(model["popular"])
    for i in items:
        if i not in known:
            close = get_close_matches(i, model["popular"], n=3)
            print(f"'{i}' is not in the dataset, so it is ignored." + (f" Did you mean: {', '.join(close)}?" if close else ""))
    basket = [i for i in items if i in known]

    # Show each suggestion with the reason it was chosen
    print("Basket:", ", ".join(basket) or "(empty)")
    for number, (item, reason) in enumerate(recommend(model, basket, rank=args.rank), 1):
        print(f"  {number}. {item}   [{reason}]")
