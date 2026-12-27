# Brad Carson named NetChoice and TechNet as examples of groups with "a front door that's labeled something differently". Both show their members, and Anthropic is one of TechNet's. Carson's Public First Action doesn't name its donors

![The title says that TechNet names its members and that Carson's Public First Action doesn't name its givers. In large words stands what Brad Carson said about other groups in Washington on the podcast Bricks and Clicks, released September 3, 2026, you have a lot of groups in DC that are really funded by the technology sector itself, Google, Meta, Amazon, but do kind of public policy work for them with a front door that's labeled something differently, like an example being NetChoice or TechNet. Under it are two prints. On June 6, 2024 TechNet, Carson's own example, wrote, TechNet Welcomes Four New Members: Anthropic, Block, Rover, and SV Angel. On April 2, 2026 a spokesperson told ABC News that Public First Action, which Carson runs, doesn't disclose its donors](CARD.png)

Brad Carson runs two groups. Americans for Responsible Innovation lobbies Congress on AI. Public First Action is a political nonprofit with three super PACs under it. On September 3, 2026 the podcast [Bricks and Clicks](https://podcasts.apple.com/us/podcast/ai-guardrails-without-gridlock-with-former-congressman/id1832732561?i=1000787647104&uo=4) had Carson on for the first one. The host asked about groups that compete with it:

> That kind of implies given what you've uh the way you've you've postured that and your explanation there, that perhaps there are other or competing organizations that may have a uh contrasting philosophical position to your group. Is that the case and how would you describe those organizations in contrast to the philosophy of your own?

In the answer Carson first names think tanks and groups that think like the own one. Then:

> you have a lot of groups in DC that are really funded by the technology sector itself, Google, Meta, Amazon, but do kind of public policy work for them with a front door that's labeled something differently, like an example being NetChoice or TechNet

> These are groups that are really technology advocacy groups, really supporting the industry position

So here are the doors.

| | TechNet | NetChoice | Public First Action |
|---|---|---|---|
| What is it? | an association of technology companies, Carson's example | an association of technology companies, Carson's other example | a political nonprofit with three super PACs, Carson runs it |
| Who is in it or behind it? | its [members](https://www.technet.org/our-story/members/) on five pages of its website ([2](https://www.technet.org/our-story/members/page/2/), [3](https://www.technet.org/our-story/members/page/3/), [4](https://www.technet.org/our-story/members/page/4/), [5](https://www.technet.org/our-story/members/page/5/)), each with its logo, 107 on December 24, 2026 | its [members](https://netchoice.org/about/) on its website, each with its logo, 31 on December 24, 2026 | "Public First Action doesn't disclose its donors" ([its spokesperson, April 2, 2026](https://www.goodmorningamerica.com/news/story/ai-industry-2026-midterms-government-regulations-looming-131610305)) |
| Anthropic? | TechNet announced it as a new member on [June 6, 2024](https://www.technet.org/media/technet-welcomes-four-new-members-anthropic-block-rover-and-sv-angel/). It is on the list on December 24, 2026 | not on the list | named itself: $20 million on [Feb. 12, 2026](https://www.anthropic.com/news/donate-public-first-action), and another $20 million on [July 21](https://www.anthropic.com/news/donation-public-first-action) |
| What does each one pay? | the list doesn't say | the list doesn't say | not known, except for what Anthropic announced |

**Google, Meta and Amazon, the three companies that Carson named, stand on both lists.**

- **The tables:** [every member on both lists](tables/members.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md). **It does not show that Carson meant Public First Action, or that anybody hid anything in that talk.**

> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. Anthropic is a member of TechNet and a donor of Public First Action. Please open the doors yourself.

## TechNet

It put out a release when Anthropic came in:

> TechNet, the national, bipartisan network of innovation economy CEOs and senior executives, today announced the addition of four new members: Anthropic, Block, Rover, and SV Angel.

## Public First Action

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. The whole answer of the group's spokesperson to ABC News:

> "Public First Action doesn't disclose its donors," Rivera-Rodriguez told ABC News. "To date, the project has raised around $50 million. The aligned super PACs will publicly disclose their contributors in their upcoming FEC reports."

The super PACs do name their donors. 85 cents of every dollar that came into them from outside came from Public First Action itself, [this page](../who_gave_to_the_two_ai_super_pac_networks_95_cents_and_15_cents/) adds it up. No filing says whose money the group passed on.

## What speaks for Carson

- **Google, Meta and Amazon, the three that Carson named, do stand on both lists.** That tech companies stand behind these two groups is right.
- **He was there for the other group, and said who started it:**

> a number of foundations got together and decided they needed an organization in Washington, DC who would advocate for what they saw as the common interest, just the the interest of the average person, not the sector itself.

- **He has said elsewhere that Anthropic gives.** On [The Chuck ToddCast](https://podcasts.apple.com/us/podcast/interview-only-w-brad-carson-ai-needs-serious-regulation/id1156592336?i=1000756111598&uo=4), March 19, 2026: "that super pac network, of which Anthropic is a contributor, I actually run that as well." And to [Inside Political Money](https://insidepoliticalmoney.com/news/the-death-star-is-overrated-inside-public-firsts-ai-counteroffensive/) in October: "Anthropic's the biggest of those donors, but there's other multimillion-dollar guys who are anonymous"
- **He was asked about groups that compete with the lobbying group,** and Public First Action isn't one. In the whole talk it doesn't come up.
- **He said "a lot of groups" and "like an example being".** TechNet and NetChoice are examples, not all.
- **A member isn't a donor.** TechNet is an association, and members of an association stand on a list. A nonprofit of Public First Action's kind mostly doesn't have to name its donors.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables and counts the members on both lists. Its last line is `count: PASS`. `--papers FOLDER` looks for every quotation in your own copies of the sources.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The large words are one unbroken piece of Q1 in [quotations.tsv](tables/quotations.tsv), and the program refuses if they aren't. The left print is the headline of TechNet's release of June 6, 2024, out of the page as it was saved on December 24, 2026, in the plain type of a browser, because TechNet's site has closed itself to programs since. The right print is a line of the article of ABC News on the page of Good Morning America. The `.json` beside each print has its source, its hash and its place.
