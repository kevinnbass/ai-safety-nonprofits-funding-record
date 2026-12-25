# The code that runs over the hackers in seven ads of the political group that Anthropic funds is the data sheet of a Hubble photo of a galaxy, taken in 1999

![A scene from an ad by Public First Action, the group that Anthropic funds: two hackers in hoods, code over them, and the large words TO KEEP THE MOST ADVANCED AI AWAY FROM THEM, with a ring around the code. Under it the code enlarged, with rings around the number u5780205r and the words the HST graph table. Beside it Hubble's photo with that number, a small bright core on dark gray, a galaxy that astronomers call the Eye of Sauron. At the bottom three lines of the telescope's public archive: Preview for U5780205R, Target Name NGC4151, Observation Date Feb 20 1999. It's a joke and not an accusation](CARD.png)

Public First Action is a political nonprofit. On August 3, 2026 it put seven ads of 30 seconds on YouTube that ask for export controls on advanced chips. From about second 19 to second 21 all seven show the same scene: two hackers in hoods at their laptops, lines of code over them, and in big letters "TO KEEP THE MOST ADVANCED AI AWAY FROM THEM". [One of the seven](https://www.youtube.com/watch?v=04IQfiDu76I).

One of the lines says "the HST graph table". HST is the Hubble Space Telescope. The code is the data sheet that comes with one of its photos, number U5780205R, of the galaxy NGC 4151. Hubble took it on February 20, 1999, and it took 300 seconds. The number stands in the ad, too: "ucal$u5780205r.x0h". And under that number the archive has [its own page on the photo](https://archive.stsci.edu/cgi-bin/mastpreview?mission=hst&dataid=U5780205R), with the galaxy and the day, and [the photo](https://archive.stsci.edu/missions/hst/public/u578/u5780205r/u5780205r_drw.jpg).

**It's a joke and not an accusation.** Scenes like this one can be bought ready-made, and nobody was told anything false. It doesn't say that China's hackers are no danger. The ads are the group's own, not those of the seven members of Congress in their titles.

- **The tables:** [every line that can be read in the ad, beside Hubble's own file](tables/the_lines.tsv), [the seven ads](tables/the_ads.tsv), [the quotations](tables/quotations.tsv).
- **The data sheets** as the telescope's archive gives them out: [this photo](data/u5780205r.txt), [the next photo of the same galaxy](data/u5780206r.txt).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** Claude, which is made by Anthropic, read the lines out of single pictures of the ads on December 24, 2026. And Anthropic funds the group. So please look for yourself: [the ad](https://www.youtube.com/watch?v=04IQfiDu76I), second 20, on a large screen, and then [the data sheet](data/u5780205r.txt).

## The code in the ad, line by line

| In the ad | In Hubble's file of this photo | The same? | In the next photo of the galaxy |
|---|---|---|---|
| `UCH3CJTM=` | `UCH3CJTM= -88.3028 / TEC cold junction #3 temperature (Celsius)` | the name | the name |
| `UBAY3TMP=` | `UBAY3TMP= 13.2302 / bay 3 A1 temperature (deg C)` | the name | the name |
| `BLEVCORR= 'COMPLETE'` | `BLEVCORR= 'COMPLETE' / Do bias level correction` | yes | yes |
| `FLATCORR= 'SKIPPED ' / Do flat field correction` | `FLATCORR= 'COMPLETE' / Do flat field correction` | no | no |
| `BLEVFILE= 'ucal$u5780205r.x0h` | `BLEVFILE= 'ucal$u5780205r.x0h ' / Engineering file with extended register da` | yes | no |
| `DARKFILE= 'uref$j2g1549cu.r3h'` | `DARKFILE= 'uref$j2g1549cu.r3h' / name of the dark reference file` | yes | yes |
| `SHADFILE= 'uref$e371355eu.r5h'` | `SHADFILE= 'uref$e371355eu.r5h' / name of the reference file for shutter sha` | yes | no |
| `GRAPHTAB= 'mtab$n9i1408hm_tmg.fits' / the HST graph table` | `GRAPHTAB= 'mtab$t2605492m_tmg.fits' / the HST graph table` | no | no |
| `UZERO = 0.0 / Zero point for output image` | `UZERO = 0.0 / Zero point for output image` | yes | yes |
| `DEC_SUN = -1.086675160382E+01` | `DEC_SUN = -1.086675160382E+01 / declination of the sun (deg)` | yes | no |
| `STDCFFP = '0x5569' / st dcf fill pattern (hex)` | `STDCFFP = '0x5569' / st dcf fill pattern (hex)` | yes | yes |
| `DARKTIME= 3.000000000000E+02 / Dark time (seconds)` | `DARKTIME= 3.000000000000E+02 / Dark time (seconds)` | yes | yes |
| `PSTPTIME= '1999.051:19:16:37 '` | `PSTPTIME= '1999.051:19:16:37 ' / predicted obs. stop time (yyyy.ddd:hh:mm:ss)` | yes | no |
| `SUN_ALT = -31.523479` | `SUN_ALT = -31.523479 / altitude of the sun above Earth's limb` | yes | no |
| `HISTORY PEDIGREE=INFLIGHT 29/08/98 - 21/08/99` | `HISTORY PEDIGREE=INFLIGHT 29/08/98 - 21/08/99` | yes | yes |
| `HISTORY PEDIGREE=INFLIGHT 16/02/1999 - 16/02/1999` | `HISTORY PEDIGREE=INFLIGHT 16/02/1999 - 16/02/1999` | yes | yes |

14 of 16 lines are the same, two of them only by their name, because their number can't be read in the ad. The other two differ. The archive made its file anew on August 25, 2009, so the code in the ad looks like an older copy of the same data sheet.

**The cross-check:** Hubble took the next photo of the same galaxy eight minutes later. Only 9 of the 16 lines are the same there. So it's this photo and not that one.

## The galaxy

[NASA](https://chandra.harvard.edu/photo/2011/n4151/) says that astronomers dubbed NGC 4151 the "Eye of Sauron", for the evil eye in "The Lord of the Rings". In 2011 it was "located about 43 million light years away from the Earth", by NASA's estimate. A newer measurement with Hubble, [by Wenlong Yuan and 17 others in 2020](https://arxiv.org/abs/2007.07888), has 15.8 megaparsecs, and that's about 50 million light years. The photo is more than 23 years older than ChatGPT, which came out on [November 30, 2022](https://en.wikipedia.org/wiki/ChatGPT).

## The seven ads

| Ad | On YouTube since | Views on December 24, 2026 |
|---|---|---|
| [Moolenaar is Fighting](https://www.youtube.com/watch?v=04IQfiDu76I) | 2026-08-03 | 888,965 |
| [Rogers is Fighting](https://www.youtube.com/watch?v=2xUbVNq2mGE) | 2026-08-03 | 914,992 |
| [Baird is Fighting](https://www.youtube.com/watch?v=GSFrrsYiBvY) | 2026-08-03 | 871,078 |
| [Davidson is Fighting](https://www.youtube.com/watch?v=TVI2eMWUcQI) | 2026-08-03 | 751,863 |
| [Shreve is Fighting](https://www.youtube.com/watch?v=UToAg458Mxs) | 2026-08-03 | 846,089 |
| [Biggs is Fighting](https://www.youtube.com/watch?v=YfvhX6SBvX4) | 2026-08-03 | 765,226 |
| [Brian Mast Is Fighting to Keep Advanced Chips From Our Enemies](https://www.youtube.com/watch?v=s4Mh11lgQJ4) | 2026-08-03 | 823,504 |

Together that's 5,861,717 views. Views can come from paid ads.

## Whose ads they are

"PAID FOR BY PUBLIC FIRST ACTION" stands at the end of the ads. [Anthropic](https://www.anthropic.com/news/donation-public-first-action) on the group, July 21, 2026: "Public First Action is a nonpartisan organization that educates the public about AI and works with Republicans, Democrats, and Independents who are serious about putting sensible AI safeguards in place."

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. ([The first](https://web.archive.org/web/20260212225202/https://www.anthropic.com/news/donate-public-first-action), [the second](https://www.anthropic.com/news/donation-public-first-action)) Anthropic says: "Both of our donations were made exclusively to support Public First Action's public education and policy mission, and cannot be used to influence the election of any candidate for federal, state, or local office." No filing says whose money paid for the ads.

In March 2026 the group misspelled "Artificial Intelligence" in another ad. That has [its own page](../the_ad_about_ai_that_misspells_artificial_intelligence/).

Corrected on Dec. 25, 2026: a newer measurement of the distance is on the page. Before that it only had the estimate of 2011.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds every line of the ad against the two data sheets and every table against this page. Its last line is `count: PASS`. It needs Python 3 and nothing else. Whoever wants the photo itself gets it from [the telescope's archive](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/u5780205r_c0m.fits), 10 megabytes.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. One scene, the code out of it, one photo and three lines of a page. The scene is the upper part of frame 488 of [the ad](https://www.youtube.com/watch?v=04IQfiDu76I), second 20.4, and the enlarged code is a piece of the same frame, nothing changed inside. The rings are ours. The photo is a piece of [the archive's own picture of it](https://archive.stsci.edu/missions/hst/public/u578/u5780205r/u5780205r_drw.jpg), credit NASA and STScI. The three lines are from [the archive's page on the photo](https://archive.stsci.edu/cgi-bin/mastpreview?mission=hst&dataid=U5780205R), whole lines, the yellow is ours. Address and hash are in the `.json` beside each cut.
