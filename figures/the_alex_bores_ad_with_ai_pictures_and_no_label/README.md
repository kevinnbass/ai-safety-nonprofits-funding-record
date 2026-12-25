# This ad for Alex Bores has AI pictures in it and doesn't say so. In 2023 he introduced a bill in New York that political ads have to say it. Google's own check found the mark of its AI

![Two pictures side by side. On the left a woman with a drink on a beach, from Public First Action's own ad of February 2026, with a ring around the words AI GENERATED IMAGERY right under her: It says so. On the right a crowd on a street at night with phones in the air, from a super PAC's ad for Alex Bores of June 2026. The man in the picture is not Alex Bores. It doesn't say so. Under them the answer of Google's own check on the crowd picture, most or all of this image was generated or edited with Google AI, and a print of the memo to Bores's bill of 2023, Voters have a right to know. A super PAC made the ad, not Bores](CARD.png)

On June 5, 2026 Jobs and Democracy PAC put an ad of 30 seconds on [YouTube](https://www.youtube.com/watch?v=iU4t_nMonHE), "Loyalty: Alex Bores". It's for Alex Bores, a member of New York's Assembly who ran for Congress. **The super PAC made the ad, not Bores.**

On December 24, 2026 the owner of this repository gave the ad to Google's own check in the Gemini app. The answer: "The visuals in this video were edited or generated with Google AI, specifically between 0:00 and 0:12, where SynthID was detected. No SynthID was detected in the audio." Then the owner gave it one picture alone, [the crowd at second 1](the_check/crowd.png). **The man in the picture is not Alex Bores.** The answer was yes, and that "most or all of this image was generated or edited with Google AI, based on a detected SynthID watermark."

Nothing in the ad says so, not on the screen and not in the voice.

- **Google's two answers, whole:** [on the ad](the_check/1_the_whole_ad.txt), [on the crowd](the_check/2_the_crowd.txt).
- **The tables:** [the ad second by second](tables/the_ad.tsv), [his bills](tables/the_bills.tsv), [the super PAC's money](tables/the_money.tsv), [every quotation with its page](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** Claude, which is made by Anthropic, noticed the pictures on December 24, 2026 and put this page together. And Anthropic funds the group that most of the super PAC's money comes from. The two checks were run by the owner of this repository, not by Claude.

## What the answers mean

SynthID is an invisible mark that Google's AI leaves in its pictures. [Google](https://support.google.com/gemini/answer/16722517?hl=en&co=GENIE.Platform%3DDesktop): "If a SynthID watermark is detected, it means all or part of the image or video was created or edited by Google's AI models." So the answers say that AI made or changed something here. They don't say which of the two, or how much.

**Not every picture up to second 12 is called AI here.** Google writes about films: "This doesn't mean it was detected in all parts of that portion of the video." **Alex Bores himself stands in those 12 seconds, from second 10 on,** and nobody says that AI made him or the people around him. Only the picture of the crowd was checked alone.

**The other 18 seconds are the cross-check.** It's the same file, and Google names no mark there and none in the sound. So the mark doesn't come from the way the film was stored or saved. The file is the one that YouTube gives out, saved on November 27 and again on December 24, 2026, both the same byte for byte.

Google's app says itself how to take such an answer: "Treat provenance signals as one data point alongside trusted reporting and ad disclosures." And: "it's best to treat watermark detection as one signal alongside other context."

## Check it yourself

1. Open [the ad](https://www.youtube.com/watch?v=iU4t_nMonHE), or take [the picture of the crowd](the_check/crowd.png).
2. Give it to the Gemini app and ask if it was made or changed with Google's AI. [Google explains how](https://support.google.com/gemini/answer/16722517?hl=en&co=GENIE.Platform%3DDesktop).
3. Look at the ad's 30 seconds for a word on AI.

## His bills

| Bill | First day | What it does | What became of it |
|---|---|---|---|
| [A7106-B](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A07106&term=2023&Summary=Y&Actions=Y&Memo=Y&Text=Y) | May 10, 2023 | political ads in New York would have to say that AI helped to make them | never became law |
| [A6453-B](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A06453&term=2025&Summary=Y&Actions=Y&Memo=Y) | March 5, 2025 | New York's AI law, the RAISE Act, for the makers of the largest AI models | signed on December 19, 2025 |
| [A6540-E](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A06540&term=2025&Summary=Y&Actions=Y&Memo=Y&Text=Y) | March 5, 2025 | AI tools have to put a note on the origin into the pictures that they make | passed the Assembly on June 4, 2026, signed on December 19, 2026 |
| [A8523](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A08523&term=2025&Summary=Y&Actions=Y&Memo=Y&Text=Y) | May 20, 2025 | campaigns for four state offices would have to keep the origin of every picture in the file, from 2030 on | in committee |
| [A10260](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A10260&term=2023&Summary=Y&Actions=Y&Memo=Y&Text=Y) | May 15, 2024 | would have narrowed New York's own rule on made-up pictures, and kept its label | never became law |

The memo to the first one, under his name: "Voters have a right to know when political and election-related advertising is using AI-created images, video, and audio" ([its page](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A07106&term=2023&Summary=Y&Actions=Y&Memo=Y&Text=Y)). The ad would have had to say: "This political communication was created with the assistance of artificial intelligence".

That bill was for "any form of media including text, image, video or sound fully or partially created or modified through the use of artificial intelligence algorithms". Google's words are "edited or generated". But it never became law, and none of the others was a rule for this ad on the day it came out.

A narrower rule did become law in 2024, in the state budget. In [his newsletter](https://nyassembly.gov/write/upload/member_files/073/pdfs/20240510_0110396.pdf) of May 2024 Bores told his voters that the budget has legislation in it that he introduced: "Now, campaigns that use AI will have to disclose that on their ads". [That rule](https://newyork.public.law/laws/n.y._election_law_section_14-106) is for pictures that pass for real, and only if whoever runs the ad knows that they are deceptive. If it covers this ad is open, see [LIMITS.md](LIMITS.md).

The memo to [the law of December 19, 2026](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A06540&term=2025&Summary=Y&Actions=Y&Memo=Y&Text=Y): "To require companies providing synthetic content creations systems providers to apply provenance data to synthetic content produced by a generative artificial intelligence system"

## Whose ad it is

Jobs and Democracy PAC is a super PAC. It has to work apart from the candidate, so its ads are "not made in cooperation, consultation, or concert with, or at the request or suggestion of, a candidate". ([The rule](https://www.law.cornell.edu/cfr/text/11/100.16))

From January 1 to June 3, 2026, two days before the ad, it took in $8,985,728.33, and $5,650,000 of it came from Public First Action, 63 percent. Through November 23 it's $15,398,985.04 of $21,025,723.37, 73 percent.

| Report to the election commission | From | To | Taken in | From Public First Action |
|---|---|---|---|---|
| [2020738](https://docquery.fec.gov/dcdev/posted/2020738.fec) | 2026-01-01 | 2026-03-31 | $4,553,408.33 | $2,650,000 |
| [2056808](https://docquery.fec.gov/dcdev/posted/2056808.fec) | 2026-04-01 | 2026-06-03 | $4,432,320 | $3,000,000 |
| [2056821](https://docquery.fec.gov/dcdev/posted/2056821.fec) | 2026-06-04 | 2026-06-30 | $11,748,995.04 | $9,748,985.04 |
| [2027566](https://docquery.fec.gov/dcdev/posted/2027566.fec) | 2026-07-01 | 2026-09-30 | $1,000 | $0 |
| [2056692](https://docquery.fec.gov/dcdev/posted/2056692.fec) | 2026-10-01 | 2026-11-23 | $290,000 | $0 |

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. ([The first](https://web.archive.org/web/20260212225202/https://www.anthropic.com/news/donate-public-first-action), [the second](https://www.anthropic.com/news/donation-public-first-action)) No filing says whose money the group passed on.

## The group's own label

Public First Action had put a label on AI pictures before. [Its ad of February 19, 2026](https://www.youtube.com/watch?v=w8TuJK0RxyU) shows a woman with a drink on the beach, and right under her it says "AI GENERATED IMAGERY". That's at about second 3.

## The ad, second by second

| Second | The picture | Words | In the stretch that Google names |
|---|---|---|---|
| 0.0 | a man in an orange hat | nothing | yes |
| 0.3 | a young man from below | nothing | yes |
| 0.6 | a woman in a blue and orange jersey, shouting in an arena | nothing | yes |
| 1.0 | THE CROWD: a street at night, phones in the air, a man above the crowd | on a banner: CHAMPS! | yes |
| 1.25 | a raised finger over a crowd at night | nothing | yes |
| 1.5 | a man in a jersey with the number 7, climbing on a pole | on a sign: DON'T BLOCK THE BOX | yes |
| 1.8 | fans with raised arms on a street at night | nothing | yes |
| 2.25 | a skyline in orange | nothing | yes |
| 2.5 | fans in an arena with signs | on the signs: BLUE & ORANGE | yes |
| 2.8 | a fan with raised fists | nothing | yes |
| 3.0 | a raised finger in an arena | nothing | yes |
| 3.3 | a full arena | nothing | yes |
| 3.9 | people in front of a bar | on the bar: O'Connell's | yes |
| 4.5 | fans inside a bar | nothing | yes |
| 5.1 | a woman with both fists up in a bar | nothing | yes |
| 5.7 | the Statue of Liberty | nothing | yes |
| 5.9 | a laundromat with a TV | nothing | yes |
| 6.4 | a corner store with a cat and a TV | nothing | yes |
| 7.3 | three men in a kitchen with a TV | nothing | yes |
| 7.9 | a barbershop | a date in the corner: NOV 14 | yes |
| 8.5 | a man at a basketball hoop | nothing | yes |
| 9.5 | a hand on a ball | nothing | yes |
| 9.7 | a court from above | nothing | yes |
| 10.0 | ALEX BORES HIMSELF in a room with other people | ALEX BORES FOR CONGRESS | yes |
| 11.5 | New York's State Capitol | ALEX | yes |
| 11.8 | a view out of a window | ALEX BORES | yes |
| 12.0 | streets and Alex Bores | ALEX BORES TOOK ON HOUSING CRISIS | no |
| 14.0 | the Capitol, the Washington Monument and Alex Bores | ALEX BORES CAP DRUG COSTS | no |
| 16.5 | a skyline and a face | ALEX BORES PROTECT MEDICARE | no |
| 17.5 | a skyline and the Supreme Court | ALEX BORES DEFEND REPRODUCTIVE FREEDOM | no |
| 19.5 | President Trump | ALEX BORES STAND UP TO TRUMP | no |
| 21.0 | people and the city | nothing | no |
| 24.0 | Alex Bores and the city | PAID FOR BY JOBS AND DEMOCRACY PAC (WWW.JOBSANDDEMOCRACY.US). NOT AUTHORIZED BY ANY CANDIDATE OR CANDIDATE'S COMMITTEE. JOBS AND DEMOCRACY PAC IS RESPONSIBLE FOR THE CONTENT OF THIS ADVERTISING. | no |
| 27.0 | Alex Bores | ALEX BORES FOR CONGRESS, and the same small lines | no |

The voice: "New Yorkers know something about loyalty. We showed up for Ewing, for Marbury, and Melo, for every team that broke our hearts a different way. We're done waiting, and so is Alex Bores. In Albany, he took on the housing crisis. In Washington, he'll cap your drug costs, protect Medicare, defend reproductive freedom, stand up to Donald Trump. The people who stuck with the city deserve a congressman who'll stick with them. Alex Bores for Congress. Jobs and Democracy PAC is responsible for the content of this advertising."

On the picture of the crowd a banner says "CHAMPS!", next to a logo in the shape of the Knicks' logo. The ad came out on June 5, and the Knicks won the title [on June 13](https://www.nba.com/news/4-takeaways-knicks-spurs-game-5). That alone would prove nothing, see [LIMITS.md](LIMITS.md).

Corrected on Dec. 25, 2026: the rule on AI in political ads that New York put into its budget in 2024 is on the page now, with what Bores told his voters about it. Before that it only stood in the limits.

## Check the tables

```sh
python3 -IB build/count.py --check
```

It holds every table and both answers against this page. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Two pictures and one print. The left picture is a piece of frame 65 of [Public First Action's ad](https://www.youtube.com/watch?v=w8TuJK0RxyU), second 2.7, and the right one a piece of frame 24 of [the ad for Alex Bores](https://www.youtube.com/watch?v=iU4t_nMonHE), second 1.0, the same picture that [Google's check](the_check/2_the_crowd.txt) was given, a little shorter at the bottom. Nothing inside of them is changed, only the ring is ours. Google's answer is set in our type. The print is from [the Assembly's page on bill A7106-B](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A07106&term=2023&Summary=Y&Actions=Y&Memo=Y&Text=Y), whole lines, each at its place in the line. Where the dashed line stands the page has more. The yellow is ours. Address and hash are in the `.json` beside each cut.
