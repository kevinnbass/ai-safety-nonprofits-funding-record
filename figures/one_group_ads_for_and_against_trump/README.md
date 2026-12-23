# One political group, two super PACs: one told voters to stand up to Trump, the other to stand with President Trump, in the same two weeks of June

![Four pictures out of the ads. Left Jobs and Democracy PAC, for Democrats: ALEX BORES STAND UP TO TRUMP, June, and ABOLISH ICE, May. Right Defending Our Values PAC, for Republicans: STAND WITH PRESIDENT TRUMP, June, and REMOVE ILLEGALS, February. Under each the line of the ad that says who paid](CARD.png)

Jobs and Democracy PAC is for Democrats and Defending Our Values PAC is for Republicans. Both got most of their money from the same nonprofit, Public First Action: 77.0 percent and 93.7 percent of what they were given, through November 23, 2026. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its gifts "cannot be used to influence the election of any candidate for federal, state, or local office" ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)), and the nonprofit has not said whose money it gave to the super PACs.

- **The tables:** [the ads side by side](tables/side_by_side.tsv), [all 63 films with their days, their words and their addresses](tables/films.tsv), [who funds the two](tables/who_funds_the_two.tsv) and [the passages quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** whose money paid for the ads, and any ad on TV or in the mail. See [LIMITS.md](LIMITS.md).

## On President Trump, June 2026

| | Who paid | For | On the screen | Spoken | On Google | |
| --- | --- | --- | --- | --- | --- | --- |
| June | Jobs and Democracy PAC | Alex Bores, New York | ALEX BORES STAND UP TO TRUMP | "stand up to Donald Trump" | 2026-06-05 to 2026-06-16 | [film](https://www.youtube.com/watch?v=iU4t_nMonHE), [second 19](stills/bores_loyalty_stand_up_to_trump.jpg), [who paid](stills/bores_loyalty_paidfor.jpg) |
| June | Defending Our Values PAC | John Cowan, Georgia, House district 11 | STAND WITH PRESIDENT TRUMP | "John Cowan will stand with President Trump" | 2026-06-03 to 2026-06-17 | [film](https://www.youtube.com/watch?v=XcAtnCR_2Dc), [second 18](stills/cowan_stand_with_trump.jpg), [who paid](stills/cowan_paidfor.jpg) |

## The same film twice, one word changed

Jobs and Democracy PAC ran one film for Colin Allred in Dallas before the primary of March 3 and again in the last eleven days before the runoff of May 26.

| | Who paid | For | On the screen | Spoken | On Google | |
| --- | --- | --- | --- | --- | --- | --- |
| February | Jobs and Democracy PAC | Colin Allred, Texas, Dallas | OVERHAUL ICE | "he'll push to overhaul ICE and end the mass raids that tear families apart" | 2026-02-26 to 2026-03-11 | [film](https://www.youtube.com/watch?v=Ytzmhqh68dQ), [second 17](stills/allred_feb_overhaul_ice.jpg), [who paid](stills/allred_feb_paidfor.jpg) |
| May | Jobs and Democracy PAC | Colin Allred, Texas, Dallas | ABOLISH ICE | "he'll push to abolish ICE and end the mass raids that tear families apart" | 2026-05-16 to 2026-05-26 | [film](https://www.youtube.com/watch?v=MsjHwsvQ1x0), [second 17](stills/allred_may_abolish_ice.jpg), [who paid](stills/allred_may_paidfor.jpg) |

Held against each other picture by picture, six a second, the two films differ from second 17.5 to 19.2 and nowhere else. The words differ in one: overhaul, abolish. That sentence was spoken again, the rest of the sound is the same recording. Why it was changed is not known.

## On immigration, the other super PAC

| | Who paid | For | On the screen | Spoken | On Google | |
| --- | --- | --- | --- | --- | --- | --- |
| February | Defending Our Values PAC | Alex Mealer, Texas, near Houston | ALEX MEALER REMOVE ILLEGALS | "remove illegals, seal the border" | 2026-02-19 to 2026-03-04 | [film](https://www.youtube.com/watch?v=gB5t-Tnbjxw), [second 8](stills/mealer_feb_remove_illegals.jpg), [who paid](stills/mealer_feb_paidfor.jpg) |
| May | Defending Our Values PAC | Carlos De La Cruz, Texas, near San Antonio | Tough on illegal immigration | "Tough on illegal immigration" | 2026-05-12 to 2026-05-27 | [film](https://www.youtube.com/watch?v=fMVIIPiEn00), [second 6](stills/delacruz_may_tough.jpg), [who paid](stills/delacruz_may_paidfor.jpg) |

The ad for Alex Mealer ran in the weeks of the first Allred film, the one for Carlos De La Cruz in the weeks of the second.

## Do the ads speak of AI?

| Side | Films here | With sound | Say AI |
| --- | ---: | ---: | ---: |
| Republicans | 16 | 15 | 0 |
| Democrats | 47 | 47 | 8 |

Seven of the eight are for Alex Bores. The other one, on Josh Gottheimer, was paid for by the nonprofit itself.

## What the group says

To Bellingcat it said: "We endorse officials who support regulating AI. The aligned PACs run ads on the issues that matter most immediately to voters in each race" ([November 2, 2026](https://bellingcat.com/news/2026/11/02/ai-super-pacs-political-advertising)). The websites of both speak of AI: "Jobs and Democracy PAC fights to elect Democrats who will stand up to Big Tech companies trying to buy their way out of sensible AI regulation." ([its page](https://www.jobsanddemocracy.us)) Defending Our Values PAC: "We support candidates committed to AI policies that protect our children from online harm, keep America ahead of China" ([its page](https://www.defendingvaluespac.com))

## Who told it before

The New York Times wrote in October that two of these ads in Texas "praise opposite positions on immigration" ([in the Philadelphia Inquirer](https://inquirer.com/news/nation-world/artificial-intelligence-companies-midterm-spending-20261002.html)), and Bellingcat compared the ads of all these groups in November.

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the films again, looks for AI in the words of each, holds the two Allred films against each other word by word, and compares this page with the tables. The last line is `count: PASS`. It needs Python 3 and nothing else. To hear an ad, open its film.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The four pictures and the four lines on who paid are the files of `stills/`, byte for byte, copied to `page/` under short names. The pictures are whole, only larger. Of the last picture of each ad the card shows the words PAID FOR BY and the name; the ad goes on with the PAC's web address and the words NOT AUTHORIZED BY ANY CANDIDATE. Which film is which, and the place of each cut, is in `build/card_settings.json`. The two shares are counted from `tables/who_funds_the_two.tsv`, without the refund of the vendor.
