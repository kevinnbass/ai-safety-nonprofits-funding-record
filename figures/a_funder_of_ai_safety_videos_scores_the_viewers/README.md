# To this AI safety funder, the average viewer is a 1

![Three values from a formula by Manifund: 0 for somebody who dies alone right after the video, 1 for the average person, up to 1,000,000,000 for an audience of just the President of the United States. Below, the paragraph cut out of the post, and the scores of the viewers of ten channels, from 12 for Robert Miles to 2 for a TikTok channel.](CARD.png)

Manifund is a nonprofit that hands out grants, and some of them pay for videos on the dangers of AI. On September 12, 2025 it published a formula that scores the viewers of such videos. The average person is a 1. Somebody who dies alone right after the video is a 0. An audience of just the President of the United States is "perhaps as high as 1,000,000,000".

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

## The formula

[The post](https://manifund.substack.com/p/how-cost-effective-are-ai-safety) asks which YouTube channels on AI safety bring the most for the money. It multiplies the minutes watched by three scores:

> Quality-adjusted viewer minute = Views × Video length × Watch % × Qa × Qf × Qm

Qa is the score for the audience, Qf for how well the message comes across, Qm for the message. On the audience:

> The default audience is set to 1 as if the average person watching is an average person (totally random sample from the human population).

> If an audience member is more influential, has more resources, or is otherwise more impactful on the world, this number goes up; vice versa if it goes down. At the extreme, you might think of a value of 0 for someone who is about to die alone on their deathbed right after they watch the video, and perhaps as high as 1,000,000,000 for an audience of just the President of the US.

On going below zero it says: "This value could, in theory, be negative", in the sense that "we'd pay for a person who was about to watch the video to have their internet shut down and the video not load". And right behind it: "though I'd suggest ignoring that".

The message gets 1 for "this is the message I most want to get across to the viewers" and minus 1 for "the exact opposite", for example "accelerate AI as fast as possible".

What a dollar buys, by the post:

> for 1 dollar, good AI safety YouTube channels generate on the order of 150-300 QAVM (or about 2.5-5 hours)

QAVM are the adjusted viewer minutes. For an ad at the Super Bowl it reckons "with perhaps a 3x audience quality adjustment for primarily US viewers".

## The audience scores, channel by channel

The first column of numbers is the picture of the table in the post. The second is [the table online](https://docs.google.com/spreadsheets/d/1vEVv2Tbezrkx5yGyxdtmaxjsz5ntjptUEfiPNsZZawc/edit?usp=sharing) as we exported it on December 30, 2026.

| Channel | Audience score, post of Sept. 12, 2025 | Audience score, table online on Dec. 30, 2026 |
| --- | ---: | ---: |
| Robert Miles AI Safety | 12 | 1 |
| Cognitive Revolution | 6 | 1 |
| FLI podcast | 6 | 1 |
| Doom Debates | 5 | 1 |
| AI In Context | 3 | 1 |
| AI Species | 3 | 1 |
| The AI Risk Network | 3 | 1 |
| Rational Animations | 3 | 1 |
| The Inside View | 2 | 1 |
| Michael Trazzi (TikTok) | 2 | 1 |
| Writing Doom (Suzy) | not in it | 1 |
| AXRP Podcast | not in it | empty |

[The same table with the other scores, the minutes and the cost](tables/audience_scores.tsv)

## The fellowship that followed

The post said: "We may push more in this direction — eg running a content creator fellowship out of Mox." The fellowship is called Frame. [Its founder writes](https://www.lesswrong.com/posts/ALBdBRas7G3kdbPSq/the-quest-to-find-the-next-big-communicators-in-ai-safety) that one of the two people behind the post, "who was also interested in this", started it together with the founder. The first round ran from January to March 2026, with "11 fellows selected out of 150+ applications".

[Frame's website](https://framefellowship.com) on the second round, "September 7 – November 15, 2026":

> We cover accommodation, meals, and a $10,000 stipend for the 10 weeks so you can go all in.

And on why it exists:

> The stories told now will shape how policymakers regulate, how journalists report, and how billions of people feel about the technology redefining their lives.

[Every quotation, with who says it, address and day](tables/quotations.tsv)

## What was counted

| What | Count | Rule |
| --- | ---: | --- |
| channels in the table of the post | 10 | every row of the picture of the table in the post |
| lowest and highest audience score in it | 2 and 12 | column "Qa"; every reading checked by multiplying the row through to its last column |
| channels with an audience score in the table online today | 11 | export of Dec. 30, 2026; one more row, AXRP Podcast, is empty |
| of these, audience score 1 | 11 | same column |
| comments under the post | 9 | different comment numbers on the saved page of comments |
| creators who wrote there that numbers about them were wrong | 2 | all comments read; both are quoted in the table of quotations |

[The same counts as a file](tables/what_was_counted.tsv)

## What speaks against a big reading

1. **The author calls it a first attempt, and no document we have shows that a grant was decided by it.** The post itself says: "I don't think that this post should cause large-scale shifts in what gets funded or what people do, but I do think cost-effectiveness is one of the things people should be looking at for the projects they pursue".
2. **Two creators called their numbers wrong, and every audience in today's table stands at 1.** One wrote of "your data errors", mostly about minutes and cost, and also found the gap between two audience scores too large. The other wrote: "The numbers for our funding are literally made up from thin air."
3. **Every charity counts its effect, and the number is for influence, not for the worth of a person.** The post points to groups for global health and animal welfare that measure theirs. Its words are "average quality/importance of the audience".
4. **Frame says that its funders have no influence on the videos.** Its words: "Our funders have no role in selecting fellows and no influence over the content, conclusions, or framing of fellows' work."
5. **The same author also gave to a channel on progress and to videos on free speech in Britain.** It was $20,000 for [the channel](https://manifund.org/projects/progress-studies-youtube-channel) and $7,500 for [the videos](https://manifund.org/projects/videos-on-uk-free-speech).
6. **The viewers of all ten channels got more than a 1.** The 1 is where the formula starts, for a random person on Earth. A mostly American audience gets "perhaps" a 3.
7. **The billion is an example at the far end.** The post says "you might think of" and "perhaps". Normal values, it says, "should center around 1-10".

[What this page does not show](LIMITS.md)

## Check it

Open the post and go to the heading "Quality of Audience (Qa)". Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every quotation and counts again. [Addresses, days and file hashes](sources.tsv). The paragraph on the card is cut out of the saved post, drawn in a browser. The marks are ours.
