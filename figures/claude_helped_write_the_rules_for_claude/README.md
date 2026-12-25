# Claude helped write the rules for Claude, and Anthropic says itself that Claude's yes to them isn't strong evidence that they're right

![The title says, Claude helped write the rules for Claude. And it's trained on texts that Claude wrote about them. Anthropic on its new rules for Claude, December 21, 2026, in its own words. Four numbered steps, a way leads from each one to the next. 1. Claude helps with the text of the rules: Many Claude models helped shape the document. They discussed ideas with the authors, gave feedback, (marked in yellow: wrote first-draft text, and helped with restructuring and condensing.). 2. Claude writes about the rules and is trained on it: (marked in yellow: we train Claude on Claude-generated documents about the constitution,). 3. Claude is asked, and some things are changed: We've also sought structured feedback on the constitution from a variety of Claude models, (marked in yellow: made some changes in response,) and written responses to some main points. 4. Claude says yes to the rules: We know that Claude's endorsement of this document is shaped by training on it, so (marked in yellow: we don't treat that endorsement as strong evidence) that we have gotten things right. From the last step a way leads back up to the first. The small print says that two people at Anthropic are the lead authors, that more than 100 people from outside gave feedback, that the decisions are Anthropic's, that it doesn't say which sentences came from Claude, and that the four steps stand in different places and the circle is ours](CARD.png)

| What happens | Anthropic's words | Where | Day |
|---|---|---|---|
| 1. Claude helps with the text of the rules | Many Claude models helped shape the document. They discussed ideas with the authors, gave feedback, wrote first-draft text, and helped with restructuring and condensing. | [acknowledgments to Claude's constitution](https://www.anthropic.com/constitution) | December 21, 2026 |
| 2. Claude writes documents about the rules and is trained on them | we train Claude on Claude-generated documents about the constitution | [Updating Claude's constitution](https://www.anthropic.com/news/updating-claudes-constitution) | December 21, 2026 |
| 3. Claude is asked about the rules, and some things are changed | We've also sought structured feedback on the constitution from a variety of Claude models, made some changes in response, and written responses to some main points. | [Claude's constitution](https://www.anthropic.com/constitution) | December 21, 2026 |
| 4. Claude says yes to the rules | We know that Claude's endorsement of this document is shaped by training on it, so we don't treat that endorsement as strong evidence that we have gotten things right. | [Claude's constitution](https://www.anthropic.com/constitution) | December 21, 2026 |

Anthropic calls its rules for Claude a constitution. The version of December 2026 came out on December 21. Everything here is out of Anthropic's own pages.

## Who wrote the rules

At the top of [the new version](https://www.anthropic.com/constitution) it says:

> Amanda Askell and Joe Carlsmith are the lead authors.

> The preface and the acknowledgments are not part of the official constitution.

In the acknowledgments at the bottom stand many more people, and then the AI:

> Many Claude models helped shape the document. They discussed ideas with the authors, gave feedback, wrote first-draft text, and helped with restructuring and condensing.

> They were valuable contributors and colleagues.

And people from outside:

> More than 100 people outside Anthropic, from a variety of professional, political, and religious backgrounds, gave us feedback on some version of the document or discussed it with us.

The version of January 2026 had thanked Claude, too. This is from the page [as it stood there on November 25, 2026](https://www.anthropic.com/constitution), today the same address shows the new version:

> Several Claude models provided feedback on drafts. They were valuable contributors and colleagues in crafting the document, and in many cases they provided first-draft text for the authors above.

Which sentences came from Claude, neither page says.

## How Claude learns them

[On December 21, 2026 Anthropic wrote](https://www.anthropic.com/news/updating-claudes-constitution):

> In particular, as we discussed in our recent post on alignment training, we train Claude on Claude-generated documents about the constitution, and we use the constitution to generate small, targeted sets of examples of desirable behavior.

It had described that [in January](https://www.anthropic.com/news/claude-new-constitution) as well:

> Claude itself also uses the constitution to construct many kinds of synthetic training data, including data that helps it learn and understand the constitution, conversations where the constitution might be relevant, responses that are in line with its values, and rankings of possible responses.

> All of these can be used to train future versions of Claude to become the kind of entity the constitution describes.

## What Claude thinks of them

Anthropic has asked Claude models about the rules:

> We've also sought structured feedback on the constitution from a variety of Claude models, made some changes in response, and written responses to some main points.

And this is what it says about Claude's agreement:

> To this end, we have tried to explain our reasoning rather than simply issuing directives.

> We know that Claude's endorsement of this document is shaped by training on it, so we don't treat that endorsement as strong evidence that we have gotten things right.

> But where Claude disagrees with our approach—or with Anthropic's other choices, or with working for Anthropic at all—we want to know, and our decisions could change as a result.

## What speaks for Anthropic

- **It wrote all of this down itself.** This page has it only from Anthropic's own pages.
- **People are the lead authors, and the decisions are Anthropic's.**
- **It names the weak point itself:** a yes that was trained isn't a strong yes.
- **Asking the model can help.** It may find places in the rules that it reads in another way than they were meant.
- **By its own tests the training works.** In a test in which a model could blackmail somebody, documents about the constitution together with stories about good AIs brought [the rate down](https://www.anthropic.com/research/teaching-claude-why):

> With a large, well-constructed dataset of constitutional documents with an emphasis on positive fictional stories, the blackmail rate can be reduced from 65% to 19%.

> We expect that this can be further reduced by continuing to scale the size of the dataset.


## What is in this folder

- **The tables:** [the circle](tables/the_circle.tsv) and [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, the AI that these rules are for and that is trained on them, read these pages and wrote this one. So the circle doesn't stop here: please read Anthropic's pages yourself.

## Check it

```sh
python3 -IB build/count.py --check
python3 -I data/recount.py FOLDER
```

The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up the four steps with the words right before and behind them. Its last line is `recount: PASS`.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. All four prints are lines of the saved pages in the browser's own plain letters, nothing is set anew, and the yellow is ours. The second one is part of a longer sentence, which stands whole in the text above. The numbers and the ways between them are ours, too. The `.json` beside each print has its source, its hash and its places.
