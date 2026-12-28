# AI prompt log

Tool: Claude Code (model: Claude Opus 5.6). Prompts are copied word for word; responses are summarised.
Add any prompts your group used in other AI tools.

## Prompt 1
> [Pasted the professor's assignment message, "Group presentation next class"]
>
> Hey help me with this. Tell me what do I work on and how to work on it and where is it that you can help me

**Response:** Explained the four steps, key terms (support, confidence, lift) and a work plan. No code.

## Prompt 2
> [Attached the Coastline Outfitters files]
>
> We could work on this particular dataset. Help me out please

**Response:** Tested product pairs in 631,654 orders. Typical lift was 0.60 and the best confidence was 2.6%.
Advised against it: the assignment names Groceries, and the Coastline generator picks products independently.

## Prompt 3
> [Attached Groceries.xlsx]
>
> See the dataset that I have shared is completely different to this dataset. I think we could go with this.

**Response:** Checked the file, compared settings, then wrote and tested `train_model.py`, `recommend.py` and `evaluate.py`.

Choices the AI made, for the group to review:

| Choice | Reason |
|---|---|
| Basket = everything one member bought, not one shopping trip | Trips average 2.5 items and gave only 37 rules with confidence of 10%+ and lift above 1, at 0.1% support |
| Support 2%, confidence 30%, lift above 1 | Accuracy was about the same as at 1% support, with far fewer rules |
| Rank by confidence, with lift as an option | Confidence found the hidden item 14.4% of the time, lift 10.0% |
| Best-seller fallback | Some baskets match no rule |

## Prompt 4
> Explain the code

**Response:** Explained the three scripts and likely questions from the professor. No code changed.

## Prompt 5
> Okay can you give me the explanation in code and then build the ppt in not more than 6 slides. Also give me talking points

**Response:** Added explanatory comments to all three scripts. The logic did not change: the rules and test results are identical.
Made `Groceries_MBA_Presentation.pptx` (6 slides) and `TALKING_POINTS.md`.

## Prompts 6-10 (finding and uploading the files)
> Where can I see the codes that you have worked on?

> You could push it onto my Github

> Not yet

> [Repository link] - here you go

> Amazing

**Response:** Explained where the files are and uploaded them to a private GitHub repository. No code changed.

## Prompt 11
> Do you think we should build a dashboard using the same python codes for this?

**Response:** Suggested one simple Streamlit page instead of a full dashboard. No code.

## Prompt 12
> Yes, build the one-page Streamlit demo

**Response:** Wrote `app.py`, which reuses the saved model and `recommend()`. Changed `evaluate.py` to also save its
results to `accuracy.json`, so the page can show them. Tested 30 baskets: the page matched `recommend()` every time.

## Prompts 13-14
> Push it

> The dashboard's not working

**Response:** Uploaded the demo page to GitHub. Later, the page itself started without errors, but no copy was running.
Added `start_demo.bat`, which starts the page with a double-click. The Python code did not change.

## Changes the group made to the AI's code

| File and line | What we changed | Why |
|---|---|---|
| | | |
