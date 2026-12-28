# Talking points

About 8 minutes in total, plus questions. The same points are in the PowerPoint speaker notes.

## Slide 1: What goes in the basket next?
*45 seconds*

- We built a Python tool that looks at what is in a shopper's basket and suggests two more products.
- For example, with yogurt and sausage in the basket, it suggests whole milk and other vegetables.
- This is called Market Basket Analysis: finding products that tend to be bought by the same people.
- We'll cover the data, the model, a live demo, an honest accuracy test, and how we used AI.

## Slide 2: From 38,765 rows to 3,898 baskets
*1.5 minutes*

- Each row in the file is one item bought by one member on one date. There are 167 products.
- We removed 759 repeated rows and tidied four product names. For example, 'cream cheese' had a trailing space.
- Our key decision was what counts as a basket. We used everything a member bought over the two years, not a single trip.
- The reason: a trip averages only 2.5 items, which gave very few useful rules. A member averages about 9 different items.
- The trade-off: our rules mean 'bought by the same member', not 'bought on the same trip'.

## Slide 3: The model learns if-then rules
*1.5 minutes*

- We used FP-Growth from the mlxtend library. It finds the same combinations as Apriori, but is usually faster.
- Support: at least 2% of members, about 78 people, must have bought the items together.
- Confidence: of the members who bought yogurt and sausage, 60% also bought whole milk.
- Lift: 46% of all members buy whole milk, so 60 divided by 46 is about 1.3. Above 1 means a positive link.
- With these settings, the model kept 790 rules.

## Slide 4: Train once, then recommend any time
*2 minutes, including the demo*

- The training script saves the rules to a file. The second script loads that file, so nothing is retrained.
- LIVE DEMO: run recommend.py with "yogurt, sausage". Then ask the class for a basket and try it.
- The tool finds rules whose 'if' items are all in the basket, puts the highest confidence first, and picks two different products.
- If no rule fits, as with baby cosmetics, it suggests best sellers, so there is always an answer.
- Backup: if the demo fails, use the three results on this slide.

## Slide 5: Our rules did not beat best sellers
*1.5 minutes*

- We tested it by hiding one item from each unseen member's basket and checking whether our two suggestions included it. We ran 3,892 tests.
- Our rules found it 14.4% of the time. Always suggesting best sellers found it 14.6% of the time, so they are practically equal.
- Ranking by lift gives less obvious suggestions, but was right only 10.0% of the time.
- When we shuffled the products at random, the rules looked almost as strong. This dataset has little real 'bought together' signal.
- So the tool works, but we would not claim it would increase sales.

## Slide 6: What we learned, and how we used AI
*1 minute*

- A rule can look good on lift and still not predict anything, so always compare against a simple baseline.
- Next, we would test on data with fuller baskets, and then run a trial in a real store.
- We used Claude Code to write the code. Open PROMPT_LOG.md and show the prompts.
- The AI first expected this dataset to have stronger patterns. Testing showed that was wrong.
- BEFORE CLASS: add any code changes your group made, and why, to PROMPT_LOG.md, and mention them here. If you made none, say so.
- Close: 'Thank you. We're happy to take questions.'
