"""EXTRA CHECK: do the rules beat simply suggesting best sellers?

Run:  python evaluate.py

Hide one item from an unseen member's basket, ask for 2 suggestions based on the
rest, and see if the hidden item is one of them. Members are split into 5 groups:
train on 4, test on the 5th, and repeat until every group has been tested
(this is called 5-fold cross-validation).
"""
import json
import random
from pathlib import Path

from recommend import recommend
from train_model import load_and_clean, make_baskets, train

baskets = make_baskets(load_and_clean())

# A fixed seed gives the same shuffle, and so the same results, every time
random.seed(42)
random.shuffle(baskets)

# Count how often each method finds the hidden item
hits = {"rules, ranked by confidence": 0, "rules, ranked by lift": 0, "best sellers only": 0}
tests = 0
for fold in range(5):
    # Train only on the other four groups, so the test members are truly unseen
    model = train([b for i, b in enumerate(baskets) if i % 5 != fold])

    # The comparison method: same best-seller list, but no rules
    no_rules = {"rules": [], "popular": model["popular"]}

    for b in baskets[fold::5]:
        if len(b) < 2:
            continue  # need one item to hide and at least one to keep
        hidden = random.choice(b)
        rest = [i for i in b if i != hidden]
        tests += 1

        # Give all three methods exactly the same test
        for name, m, rank in (("rules, ranked by confidence", model, "confidence"),
                              ("rules, ranked by lift", model, "lift"),
                              ("best sellers only", no_rules, "confidence")):
            # True counts as 1 and False as 0
            hits[name] += hidden in [item for item, _ in recommend(m, rest, rank=rank)]

print(f"\nHidden item found in the 2 suggestions ({tests:,} tests):")
for name, h in hits.items():
    print(f"  {name:<30}{h / tests:.1%}")

# Save the results so the demo page (app.py) can show them
results = {"tests": tests, "accuracy": {name: h / tests for name, h in hits.items()}}
(Path(__file__).parent / "accuracy.json").write_text(json.dumps(results, indent=2))
