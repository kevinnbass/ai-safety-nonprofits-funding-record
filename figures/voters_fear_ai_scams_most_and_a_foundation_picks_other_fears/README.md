# American voters told a foundation what worries them most about AI: scams. The foundation wrote that stopping them "does nothing for the wider fight for responsible AI" and picked three other worries

![The title says, What worries American voters most about AI? Scams came first. The foundation that asked them picked three other worries. Below it are eight bars, what worries voters about AI in the foundation's own poll. Scams and deceit, 41, left out. Losing clear thinking, 29, picked to build a movement on. Lost jobs, 28, left out. Losing control of AI, 23, left out. Danger to children, 22, picked to build a movement on. AI decides on money and care, 22, left out. The rich get richer, 18, picked to build a movement on. Losing touch in families, 18, left out. Under them are two prints out of the foundation's article of December 15, 2026. The first one says that defrauding people is already illegal, and marked in yellow, that stopping this does nothing for the wider fight for responsible AI. The second one says that three of these issues do have the makings of an effective social movement, child protection, critical thinking and inequality. The small print says who the foundation is, that all of this stands on its own blog, whom it asked, and that its chart doesn't say what the numbers are a share of](CARD.png)

This is about one article. Two people of the Seismic Foundation, Philip Trippenbach and Isabella Scala, wrote it on December 15, 2026, on [the foundation's own blog](https://thefaultlineseismic.substack.com/p/foreshocks-revealing-the-three-publics). In summer 2026 the foundation had asked voters all over the country what worries them about AI, in "Two national surveys of 4,000 registered voters each". The foundation says about itself: "Strategic marketing communications and campaign orchestration for the responsible AI movement." ([its page](https://www.seismic.org/))

## The poll

| Place | The worry | Number | Picked |
|---:|---|---:|---|
| 1 | AI being used to deceive, manipulate, or scam people | 41 | no |
| 2 | AI eroding people's ability to think critically or deeply | 29 | **yes** |
| 3 | AI upending the economy and taking a large number of people's jobs | 28 | no |
| 4 | That we lose control of AI with a catastrophic impact on humanity | 23 | no |
| 5 | AI exposing children to predators, surveillance, and apps built to manipulate | 22 | **yes** |
| 6 | AI making important decisions about my money, my healthcare, or my benefits | 22 | no |
| 7 | AI making the rich richer at the expense of the rest of us | 18 | **yes** |
| 8 | AI replacing and endangering real connection in families and relationships | 18 | no |

The words of the eight worries are the foundation's. They and the numbers stand in a chart that is a picture ([the chart](https://substackcdn.com/image/fetch/$s_!Z4xh!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F06acd375-571b-4c2a-96ab-1916e66061a5_1702x536.png)). Claude read it by eye, and a program measured the bars. The chart doesn't say what the numbers are a share of. "Picked" is ours: these are the three that the article goes on with.

## How three were picked

The article asks a question and answers it:

> How could we get Americans to act on their worries about AI? Our first step was to find the themes that lend themselves to mobilization.

On scams:

> While scams and deepfakes are the most commonly cited negative effects of AI, defrauding people is already illegal, and stopping this does nothing for the wider fight for responsible AI.

On jobs and on losing control of AI:

> Meanwhile, worries about jobs and catastrophic risk lack the ingredients of an effective social movement because there are no shared harms or identities to mobilize around.

And on the three:

> On the other hand, we found that Americans focused on three of these issues do have the makings of an effective social movement. These are child protection, critical thinking, and inequality.

Right behind it: "The groups clustering around these issues are the closest to mobilization and offer a realistic path to creating a broad social movement."

For the sixth and the eighth worry, decisions on money and care and connection in families, the article gives no reason of their own. It only says: "Of the eight concerns, only three offer viable approaches to public mobilization."

## Why parents come first

> The Parents are the first and strongest of the publics we identified in Foreshocks, because they have all four characteristics strongly in place.

One of the four is that somebody listens to you. The article has an example:

> Take this contrast, for example: if someone says, "Senator, I represent the parents of Minnesota," they will be listened to. Someone who says, "Senator, I'm unemployed and angry at the billionaires," is far easier to ignore.

Then it says about the parents: "Children are the gateway, not the destination: their concern runs from catastrophic risk to threats to democracy." That's a sentence on what these parents worry about. It doesn't say that the foundation wants something else than what it tells them.

## The raw material

> These three groups are the raw material of any public movement to regulate AI effectively in America.

The three groups are parents, mostly young people, often in low-prestige jobs, whom the article calls the Precariat, and educated professionals. The article says what fits each of them, too. For the second group: "The narrative frame that works best is simple: "it's not fair!""

## The ads in Utah

On December 10, 2026, five days before the article, [a release](https://finance.yahoo.com/technology/ai/articles/whos-parenting-kids-utah-campaign-150000423.html) came out: "Child First Policy Center and Seismic Foundation today launched a statewide public awareness campaign to expose the disturbing advice unregulated AI chatbots are giving children." The subtitle says who's behind it: "Backed by Child First Policy Center and Seismic Foundation". And the website for the parents: "Parents can watch the campaign films and find resources at demandAIregulation.com". We have [a page on that campaign](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/they_tested_which_ai_fear_moves_people_and_the_end_of_the_world_came_in_last) and on an older test of the foundation.

## What speaks for the foundation

- **It gives its reason,** and it stands in the same sentence: fraud is already illegal.
- **The article says all of this in the open,** on the foundation's own blog.
- **Two of the three aren't small worries.** Clear thinking came second. Children came fifth, one point behind losing control of AI.
- **It left out the end of the world, too.** Losing control of AI isn't one of the three.
- **Most people it asked want rules.** "70% of Harris voters and 63% of Trump voters back increasing rules on AI companies".
- **Every campaign looks for the words that work.** After the survey, more people were for rules. The article says: "The public is also persuadable."

- **The tables:** [the eight worries](tables/the_eight_worries.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the article and wrote this page. Rules for AI companies would be rules for Anthropic. Please read the article yourself, it takes five minutes.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The chart is a picture, so please look at that one yourself.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Each bar is one row of [the_eight_worries.tsv](tables/the_eight_worries.tsv), in the foundation's own order, and all have the same scale. The dark ones are the three that its article calls the makings of a movement. The numbers stand in the foundation's chart, and the program measures its bars again. The two prints are whole sentences of the article, as a browser shows the saved page. The yellow is ours. The `.json` beside each print has its source, its hash and its places.
