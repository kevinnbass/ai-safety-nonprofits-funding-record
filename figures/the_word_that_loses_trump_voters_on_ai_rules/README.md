# The word that loses Trump voters on AI rules

![The first paragraph of a memo by Athena Insights with one sentence marked: Almost all of the drop in support comes from Republicans and Trump voters. Below, the share who said yes to one question with three words. Trump voters: guardrails 77%, regulations 69%, a slowdown 59%. Harris voters: guardrails 89%, regulations 88%, a slowdown 85%.](CARD.png)

Athena Insights, a group founded by a former spokesperson for Nancy Pelosi, had one question on AI asked with three different words. Among Trump voters 77% said yes to "guardrails", 69% to "regulations" and 59% to "a slowdown". From the first word to the last that is 18 points. Among Harris voters it was 4 points, from 89% to 85%.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

## The question

[The memo](https://docs.google.com/document/d/1eExf-qb9z9cd2Hlepg0p86gT-IeM9B5AkKs7uBP_lQs/edit) of December 11, 2026 prints it with each of the three words. This is the one with "guardrails":

> How much would you support or oppose the federal government imposing guardrails on the development and release of new AI technology to ensure it's done safely?

Every person got one of the three words, by chance. "Yes" here means strongly or somewhat support. The memo's sentence on who moved:

> Almost all of the drop in support comes from Republicans and Trump voters.

## Every group in the memo's table

Ipsos asked 2,148 US adults from November 4 to 13, 2026, and, separately, 1,504 registered voters in Arizona, Georgia, Iowa, Michigan, Pennsylvania and Wisconsin. Percent who said yes. The last column is our subtraction.

| Asked | Group | "guardrails" | "regulations" | "a slowdown" | guardrails minus slowdown |
| --- | --- | ---: | ---: | ---: | ---: |
| US adults | All | 73 | 71 | 66 | 7 |
| US adults | Democrats (incl. lean) | 79 | 77 | 76 | 3 |
| US adults | Republicans (incl. lean) | 73 | 71 | 59 | 14 |
| US adults | Harris 2024 voters | 89 | 88 | 85 | 4 |
| US adults | Trump 2024 voters | 77 | 69 | 59 | 18 |
| US adults | Did not vote in 2024 | 59 | 60 | 60 | -1 |
| six battleground states | All | 81 | 76 | 70 | 11 |
| six battleground states | Democrats (incl. lean) | 88 | 80 | 82 | 6 |
| six battleground states | Republicans (incl. lean) | 78 | 73 | 61 | 17 |
| six battleground states | Harris 2024 voters | 85 | 87 | 82 | 3 |
| six battleground states | Trump 2024 voters | 78 | 75 | 59 | 19 |
| six battleground states | Did not vote in 2024 | 76 | 61 | 69 | 7 |

[The same table as a file](tables/three_words_by_group.tsv)

## Who runs the group, and what it says it does

[Its team page](https://www.athenainsights.org/team.html) says that its founder "served as a senior advisor and spokesperson for House Speaker Nancy Pelosi, President Obama's reelection campaign" and others, and worked on the messages for the Affordable Care Act, the January 6th Committee and Obama's climate plan. [Its front page](https://www.athenainsights.org/):

> We use the best market-research tools to uncover the most persuasive narrative strategies — and give them away for free.

## The climate group's word list

The head of the Potential Energy Coalition sits on Athena's board. That climate group has [a guide on how to talk](https://canada.citizensclimatelobby.org/wp-content/uploads/2024/07/Talk-Like-a-Human.pdf). Three of the 12 pairs on its page 16:

| Say less of this | and more of this |
| --- | --- |
| Climate change | Extreme weather |
| Ban | Upgrade |
| Carbon tax | Pollution fine |

## The other side uses the word, too

[A guide by Independent Women's Voice](http://www.iwvoice.com/wp-content/uploads/2026/10/Messaging-Guide_AI-Data-Centers.pdf) tells conservatives who like AI how to talk about it. It has them drop "Anti-regulation". In the next row it has them say that we "need to maintain a balanced approach which adds guardrails while encouraging growth".

So both sides can say guardrails, and the word doesn't tell you what the rule does.

[Every quotation, with who says it, document, address and day](tables/quotations.tsv)

## What was counted

| Where | What | Count |
| --- | --- | ---: |
| Independent Women's Voice, 2026-10 | regulat | 1 |
| Independent Women's Voice, 2026-10 | safeguard | 0 |
| Independent Women's Voice, 2026-10 | guardrail | 1 |
| Memo, US adults | group with the largest gap | Trump 2024 voters, 18 points |
| Memo, six battleground states | group with the largest gap | Trump 2024 voters, 19 points |
| Memo, survey | groups of which extra people were asked | 7 |
| Potential Energy Coalition, page 16 | pairs of words, less of this and more of this | 12 |

"regulat" finds regulation, regulate, regulating and the like. [The counts with their rules](tables/what_was_counted.tsv)

## What speaks against a big reading

1. **A slowdown isn't a guardrail.** They may have tested a policy and not a word. Trump voters may just know the difference.
2. **"Guardrails" and "regulations" did about the same among all Americans.** It was 73% and 71%, and the memo says: "Neither sample showed a significant difference". Among Trump voters it was 77% and 69%, but the memo gives no test for that step.
3. **Pollsters do this every day, and the group publishes it for everybody.** It calls its research independent and says that it gives the results away for free.
4. **Nothing here shows that anybody has used the memo.**
5. **The other side has a word list, too.** [A guide by Independent Women's Voice](http://www.iwvoice.com/wp-content/uploads/2026/10/Messaging-Guide_AI-Data-Centers.pdf) tells conservatives who like AI not to say "Anti-regulation", and to speak of adding guardrails.
6. **Most Trump voters still said yes to a slowdown.** It was 59%. The memo says that "overall support for all three is high".
7. **The 18 points are our subtraction, 77 minus 59.** The memo sets the slowdown against the two other words together. For Trump voters that makes 15 points, and 17 in the six states.
8. **The findings are preliminary.** The memo says so. It also says: "Margins of error are larger for subgroups."

## Check it

Open the memo and read its table "Total support". Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation and reads the numbers again. That needs `pdftotext`, too. [Addresses, days and file hashes](sources.tsv). The paragraph on the card is cut out of page 1 of the memo's print. The mark is ours.
