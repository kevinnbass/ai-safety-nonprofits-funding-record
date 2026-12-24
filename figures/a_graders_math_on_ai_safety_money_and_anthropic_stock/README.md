# Somebody who used to grade AI companies on safety did the math on the movement's money. Its donors have $40 billion elsewhere, and $100 billion comes out of Anthropic's stock, by a guess that says it's a guess

![A print of the sentence in which Zach Stein-Perlman says that the givers of the AI safety movement have too much Anthropic stock. Two bars by the guess in the same post, $100 billion out of Anthropic's stock and $40 billion that these givers have elsewhere. Then the seven grades for safety at AI Lab Watch, Anthropic first with 28 percent, DeepMind 20, OpenAI 18, Meta 5, xAI 4, Microsoft 3, DeepSeek 1. No page we found says that a grade was changed for money](CARD.png)

In July 2026 Zach Stein-Perlman wrote on [LessWrong](https://www.lesswrong.com/posts/Qm7M943R9cgWNqdwP/current-views-on-large-scale-longtermist-philanthropy), a forum of the AI safety movement, how much money there will ever be for AI safety: "AI safety philanthropists have some $40B outside of Anthropic equity", and "Anthropic is currently worth $1.5T and around 7% of it will be donated to good AI safety stuff, so that's present value $100B". New donors would come on top, the post has no number for them. The conclusion: "Shareholders should probably sell most of their stake as soon as they can: AI safety philanthropists are massively overexposed to Anthropic and you can get similar returns elsewhere, not to mention that money may be more valuable in worlds where Anthropic fails." Until September 2025 Stein-Perlman ran [AI Lab Watch](https://ailabwatch.org/), a website that gave seven AI companies a score for safety. This page has the math, the scores, and who paid for the website.

**No page that we found says that a score was changed for money, or that Anthropic paid for one.** The website was a tough grader, and nobody got more than 28 percent.

- **The tables:** [the math](tables/the_math.tsv), [the scores](tables/the_scores.tsv), [the grants](tables/the_grants.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** The pages were read and the rows counted by Claude, which is made by Anthropic, the company in this story. So please open them yourself: [the post of July](https://www.lesswrong.com/posts/Qm7M943R9cgWNqdwP/current-views-on-large-scale-longtermist-philanthropy), [the post of September](https://www.lesswrong.com/posts/ptirZBteKd3o4FAFe/most-anthropic-equity-that-will-ever-be-used-for-longtermist), [the scores](https://ailabwatch.org/), [the fund's list](https://survivalandflourishing.fund/2025/recommendations).

## The math

| From where | Dollars | Share |
|---|---:|---:|
| outside of Anthropic | $40,000,000,000 | 29 percent |
| out of Anthropic's stock | $100,000,000,000 | 71 percent |

The 7 percent come with a footnote that shows how they are made: "Quick guesses, don't defer: after series H, Anthropic's ownership is like 10% founder (of which 17% will be spent on good AI safety stuff), 24% staff (of which 65% is pledged for donation and 14% will be donated well), 66% investors (of which 5% are AI safety philanthropists, of which 70% will donate well) for a total of 10%*17% + 25%*14% + 65%*5%*70% = 7.5% AI safety, fudge down to 7%." Three groups own the company in it, and this is what each is good for:

| Owners of Anthropic | Their part of the company | The part of that for AI safety | Together |
|---|---:|---:|---:|
| founders | 10 percent | 17 percent | 1.7 percent |
| staff | 25 percent | 14 percent | 3.5 percent |
| other investors | 65 percent | 5 percent, and 70 percent of that | 2.275 percent |
| **together** | | | **7.475 percent**, in the post 7.5 and then "fudge down to 7%" |

Two months later came [a second post](https://www.lesswrong.com/posts/ptirZBteKd3o4FAFe/most-anthropic-equity-that-will-ever-be-used-for-longtermist): "The philanthropic portfolio is overexposed to Anthropic. A large fraction of the philanthropic portfolio is in Anthropic (and will be even after lockup ends)." And in it: "if we were allocating the philanthropic endowment without anchoring on the fact that it's currently mostly in Anthropic, we'd only invest a small fraction in Anthropic"

**The reasons are about returns.** Other investments can pay as much, and the money is worth more where Anthropic fails, because then there is less of it. In neither post does a word like "conflict", "independent" or "bias" come up. In passing the second one says: "In terms of AI safety, Anthropic being the leading AI company is good, but that doesn't mean it increases the value of marginal money."

## The scores

AI Lab Watch, [its first page](https://ailabwatch.org/), as of September 2025:

| Company | Overall score |
|---|---:|
| Anthropic | 28 percent |
| DeepMind | 20 percent |
| OpenAI | 18 percent |
| Meta | 5 percent |
| xAI | 4 percent |
| Microsoft | 3 percent |
| DeepSeek | 1 percent |

"I stopped maintaining this website in September 2025. Work on what AI companies should do in terms of safety and what they are doing is now being done by METR, Guidelight, Midas, and others."

## Who paid for the website

"AI Lab Watch is funded by SFF and me." ([AI Lab Watch, "About"](https://ailabwatch.org/about)) SFF is the Survival and Flourishing Fund. Its lists name the giver, the group and the sum:

| List | Giver | Group | Dollars | of it already given ahead | of it a matching pledge |
|---|---|---|---:|---:|---:|
| [2025](https://survivalandflourishing.fund/2025/recommendations) | Jaan Tallinn | AI Lab Watch | $371,000 | $170,000 | $0 |
| [2025](https://survivalandflourishing.fund/2025/recommendations) | Jaan Tallinn | Model Evaluation & Threat Research (METR) | $548,000 | $120,000 | $428,000 |
| [2026](https://survivalandflourishing.fund/2026/recommendations) | Jaan Tallinn | Model Evaluation & Threat Research (METR) | $2,201,000 | $165,000 | $1,426,000 |

Tallinn led Anthropic's first funding round: "The Series A round was led by Jaan Tallinn, technology investor and co-founder of Skype." ([Anthropic, May 28, 2021](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems))

## The rule of the group that does the work now

METR's [policy on conflicts of interest](https://metr.org/coi-policy.pdf), on gifts: "We decline donations made by or at the direction of frontier AI companies or their employees." With a footnote: "For example, we have declined grants offered by the founders of multiple AI companies." On its board: "Employees of frontier AI companies, or individuals with a substantial fraction of their net worth invested in a frontier AI company, are not eligible to serve on METR's board." The part on gifts doesn't mention people who have invested in an AI company. And one more footnote: "It does not prohibit funding from a public grantmaking organization that itself has received funding from frontier AI company employee(s), so long as such employee(s) are uninvolved in grantmaking decisions."

On [its own page](https://metr.org/about) METR writes: "METR has not accepted funding from AI companies, though we make use of significant free tokens".

## Check it

```sh
python3 -IB build/count.py --check
```

It does the math again, holds every table against this page and every quotation against the table. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. A print, two bars and one row of numbers. The print is one whole sentence of [the post of July](https://www.lesswrong.com/posts/Qm7M943R9cgWNqdwP/current-views-on-large-scale-longtermist-philanthropy), as the page shows it in a narrow window. The yellow is ours. Address and hash are in the `.json` beside the cut. The bars stand on one scale and come from [the math](tables/the_math.tsv), the grades from [the scores](tables/the_scores.tsv). Orange is Anthropic, its stock and its grade.
