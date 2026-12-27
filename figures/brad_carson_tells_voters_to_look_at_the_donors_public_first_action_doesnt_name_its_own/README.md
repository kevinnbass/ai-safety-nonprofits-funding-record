# Asked what red flags voters should look for in candidates on AI safety, Brad Carson names the donors first. Public First Action, the group that Carson runs, doesn't disclose its own

![The title says, look at the donors, Brad Carson tells voters, his Public First Action doesn't name its own. On the podcast Lever Time, out on December 3, 2026, the journalist David Sirota asks about candidates for president, should they be looking at who specifically are these candidates' donors. First on Carson's list is who your donors are going to be. A print of ABC News of April 2, 2026 says that Public First Action doesn't disclose its donors. Under it are three lists. A candidate and a super PAC have to name everybody who gives over $200. Public First Action mostly doesn't have to, and its list has one name, Anthropic, which said so itself, and empty lines](CARD.png)

Brad Carson is a former congressman who wants more rules for AI. He runs Public First Action, a political nonprofit with three super PACs under it. On December 3, 2026 the podcast [Lever Time](https://www.levernews.com/he-wants-to-slow-down-ai-why-did-anthropic-give-him-money/) came out with David Sirota talking to him. Near the end, at 60:01, Sirota asks about the next Democratic race for the White House:

> For democratic primary voters, what two or three concrete commitments do you think should distinguish in their minds a candidate who is serious about AI safety from one merely perhaps paying lip service to the issue? Like what are some red flags that they should be watching for when they see different democratic presidential candidates talk about this? Are there red flags in their policy proposals? Should they be looking at who specifically are these candidates' donors? Should they be looking at their voting record?

**Carson, at 60:44:**

> I think most Democratic candidates will have the right talking points. You can't run for office these days without the appropriate, like, consultant telling you exactly what to say. Uh and people are going to be pretty hard on the industry, cuz that's where the people have moved. I would look at a couple of things, none of which alone are dispositive, but, in combination, might be revelatory. One is yes, who your donors are going to be. We know that Big Tech is trying to get back in to the Democratic Party. Now that we've taken control in D.C., they've been, you know, on the outs, they're deeply fearful of what Democrats are going to do. You know, are you doing fundraisers at Marc Andreessen's home? You know, is he raising money for you? Again, that's not a disqualifier, but it says something about you, because he's not going to be a friend to most of the policies that I think are really important.

His second point is "a bit of humility", the third is "hiring the right people around you".

Now the same question to his own group. On April 2, 2026 the spokesperson of Public First Action told [ABC News](https://www.goodmorningamerica.com/news/story/ai-industry-2026-midterms-government-regulations-looming-131610305):

> "Public First Action doesn't disclose its donors," Rivera-Rodriguez told ABC News. "To date, the project has raised around $50 million. The aligned super PACs will publicly disclose their contributors in their upcoming FEC reports."

- **The tables:** [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md). **It does not show that a rule was broken, or that Carson hid Anthropic's money.**

> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. Anthropic is the biggest donor of Public First Action that is known. Please listen to the answer yourself. A machine wrote the text of the talk.

## What is known about the donors

- **Anthropic,** because it said so itself. Anthropic announced $20 million for Public First Action on [Feb. 12, 2026](https://www.anthropic.com/news/donate-public-first-action), and another $20 million on [July 21](https://www.anthropic.com/news/donation-public-first-action). It says that its money can't be used to influence elections.
- **Others, without a name.** Carson to [Inside Political Money](https://insidepoliticalmoney.com/news/the-death-star-is-overrated-inside-public-firsts-ai-counteroffensive/), October 9, 2026: “Anthropic’s the biggest of those donors, but there’s other multimillion-dollar guys who are anonymous,” he said.
- **The three super PACs name their donors, they have to.** 85 cents of every dollar that came into them from outside came from Public First Action itself. [This page](../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/) adds it up. No filing says whose money the group passed on.

## Who has to name donors

| | Has to name its donors? |
|---|---|
| A candidate for Congress or the White House | yes, everybody who gives more than $200 in an election cycle ([the law](https://www.law.cornell.edu/uscode/text/52/30104), (b)(3)(A), and for House and Senate also [the FEC](https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/)) |
| A super PAC | yes, everybody who gives more than $200 in a year ([the same law](https://www.law.cornell.edu/uscode/text/52/30104)) |
| A nonprofit of Public First Action's kind | mostly not. Inside Political Money on this one: It’s impossible to verify these figures or fully identify contributors since Public First Action, a 501c4, does not have to disclose its donors. |

So a voter can look up the donors of every candidate that these super PACs ran ads for, but not those of the group that stands on top of them.

## What speaks for Carson

- **He didn't duck in that talk.** Sirota had asked at 51:00 about Anthropic's donations and people who are "a little bit suspicious of that". Carson answered and spoke about Anthropic by name.
- **He said that none of his points decides it alone.** They are "none of which alone are dispositive, but, in combination, might be revelatory", and raising money at Marc Andreessen's home is "not a disqualifier".
- **He spoke of candidates and not of groups.** A candidate has power over laws, a political group hasn't.
- **Sirota had named the donors in the question.** Carson put them first, but he didn't bring them up out of the blue.
- **The group says openly that it doesn't name its donors,** and it's legal.
- **The other side does it, too.** Leading the Future gets most of its money from Marc Andreessen's firm and from OpenAI's president and his wife, and it has a nonprofit of its own, Build American AI, and that one [names no donors either](../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/).

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks for every quotation in your own copies of the sources.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The question and the answer are one unbroken piece each of Q1 and Q2 in [quotations.tsv](tables/quotations.tsv), and the program refuses if they aren't. Both stand word for word in both texts that a machine wrote of the talk. The print is a line of the article of ABC News on the page of Good Morning America, and the `.json` beside it has its source, its hash and its place. The five lines on the first two lists stand for any number of donors, the four empty ones on the third as well: nobody outside knows how many there are.
