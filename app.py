"""DEMO PAGE: choose a basket and see 2 suggestions in the browser.

Run:  python -m streamlit run app.py

This page trains nothing. It loads the saved model and calls the same
recommend() function as the command-line tool, so both give the same answers.
Streamlit reruns this file from top to bottom each time you change something.
"""
import json
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

from recommend import MODEL_FILE, recommend

ACCURACY_FILE = Path(__file__).parent / "accuracy.json"  # written by evaluate.py

st.set_page_config(page_title="What goes in the basket next?", page_icon="🛒")
st.title("What goes in the basket next?")

# Stop with a clear message if the model has not been trained yet
if not MODEL_FILE.exists():
    st.error("No saved model found. Run train_model.py first.")
    st.stop()
model = joblib.load(MODEL_FILE)

# --- Inputs -----------------------------------------------------------------
# A list of known products means nobody can misspell one
basket = st.multiselect("Items in the basket", sorted(model["popular"]),
                        default=[i for i in ("yogurt", "sausage") if i in model["popular"]],
                        placeholder="Search for a product")
rank = st.radio("Rank suggestions by", ["confidence", "lift"], horizontal=True, format_func=str.capitalize,
                help="Confidence: how often the rule is right. Lift: how much better than chance it is.")

# --- Suggestions ------------------------------------------------------------
st.subheader("We suggest")
if basket:
    for column, (item, reason) in zip(st.columns(2), recommend(model, basket, rank=rank)):
        with column.container(border=True):
            st.markdown(f"### {item}")
            st.caption(reason)

    # Explain which items had a say. An item counts if it is on the IF side of a
    # rule that fits this basket and suggests something not already in it.
    chosen = set(basket)
    fitting = [r for r in model["rules"] if r["if"] <= chosen and r["then"] not in chosen]
    matched = [i for i in basket if any(i in r["if"] for r in fitting)]
    unmatched = [i for i in basket if i not in matched]
    if matched:
        st.caption(f"Items with a matching rule: {', '.join(matched)}.")
    if unmatched:
        st.caption(f"No matching rule, so no effect on the suggestions: {', '.join(unmatched)}.")
else:
    st.info("Add at least one item to get suggestions.")

# --- Accuracy ---------------------------------------------------------------
if ACCURACY_FILE.exists():
    result = json.loads(ACCURACY_FILE.read_text())
    st.subheader("How accurate is it?")
    st.write(f"We hid one item from each unseen member's basket ({result['tests']:,} tests) and "
             "checked how often the 2 suggestions included it.")
    data = pd.DataFrame(result["accuracy"].items(), columns=["method", "accuracy"])
    base = alt.Chart(data).encode(
        x=alt.X("accuracy", axis=None),
        y=alt.Y("method", sort="-x", title=None, axis=alt.Axis(labelLimit=250, labelFontSize=14, ticks=False, domain=False)))
    bars = base.mark_bar(color="#2F7D57", size=28)
    labels = base.mark_text(align="left", dx=6, fontSize=14, color="#1E2B25").encode(text=alt.Text("accuracy", format=".1%"))
    st.altair_chart((bars + labels).properties(height=150))
