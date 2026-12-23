# The same ad, one word changed: "overhaul ICE" in February, "abolish ICE" in May

![Two stills of one ad for Colin Allred, the same person in the same shirt under the same sky. In February the word over the picture is OVERHAUL ICE, in May it is ABOLISH ICE. Both paid for by Jobs and Democracy PAC](CARD.png)

Jobs and Democracy PAC, a super PAC, ran an ad for Colin Allred, who was running for Congress in Dallas. It ran twice in 2026, before two elections. Between them one word was changed.

| Film | Word on the screen | First day | Last day | Paid to Google | Shown by Google | The ad |
| --- | --- | --- | --- | --- | --- | --- |
| February | **OVERHAUL ICE** | February 26, 2026 | March 11, 2026 | $15,000 to $20,000 | 700,000 to 800,000 times | [Google](https://adstransparency.google.com/advertiser/AR05748421895829585921/creative/CR04269630983273185281?region=US) |
| May | **ABOLISH ICE** | May 16, 2026 | May 26, 2026 | $9,000 to $10,000 | 500,000 to 600,000 times | [Google](https://adstransparency.google.com/advertiser/AR05748421895829585921/creative/CR06657623247841918977?region=US) |

The sentence in February: "Back in Congress, he'll push to overhaul ICE and end the mass raids that tear families apart."

The sentence in May: "Back in Congress, he'll push to abolish ICE and end the mass raids that tear families apart."

- **The stills:** [February](stills/overhaul_ice_february.png), [May](stills/abolish_ice_may.png), both at second 18.5, as they are in the films.
- **The tables:** [the two films](tables/the_two_films.tsv), [every word spoken in each](tables/the_words_spoken.tsv), [the picture compared, six times a second](tables/picture.tsv), [the sound compared, four times a second](tables/sound.tsv), [the elections](tables/elections.tsv), [the ad near Houston](tables/the_other_side.tsv).
- **What it does not show:** why the word was changed. See [LIMITS.md](LIMITS.md).

## The two films held against each other

Both are 30 seconds long.

- **Picture:** 180 pairs of frames. They differ from second 17.5 to 19.2, while the word is on the screen, and nowhere else.
- **Sound:** 120 quarter seconds. It is the same recording but for seconds 16.75 to 22.00. That is the one sentence, spoken again.

## The two elections

The first film ran over the Democratic primary of March 3, 2026, in which Colin Allred came first with 44.0 percent. The second ran in the last days before the runoff of May 26, 2026, which Allred won with 54.0 percent.

## Who paid

Both films say at the end that Jobs and Democracy PAC paid for them. More than three of every four dollars given to that super PAC came from Public First Action, a nonprofit that Anthropic funds ([who paid for the ads](../who_paid_for_the_public_first_ads/)). Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its gifts cannot be used for elections ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)).

The same nonprofit is the largest giver of a second super PAC, Defending Our Values PAC, on the side of the Republicans. From February 19, 2026 to March 4, 2026 that one ran an ad for Alex Mealer near Houston with the words "REMOVE ILLEGALS" ([Google](https://adstransparency.google.com/advertiser/AR02404235289716326401/creative/CR16451648622740635649?region=US)).

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/compare.py FILM_OF_FEBRUARY FILM_OF_MAY
```

The first one holds this page against the tables, the last line is `count: PASS`. The second one compares the two films again. They are at the addresses in [the two films](tables/the_two_films.tsv), with the SHA-256 of the copies that were compared, and they are not kept here. It needs Python 3 and ffmpeg.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT_FEBRUARY.png` and `page/CUT_MAY.png` are the two stills in `stills/`, byte for byte, on the card only larger. `page/CUT_MAY_PAID.jpg` is a picture of the same film of May, second 28.5; the line PAID FOR BY JOBS AND DEMOCRACY PAC is cut from it, and the film of February ends with the same line. The place of the cut is in `build/card_settings.json`.
