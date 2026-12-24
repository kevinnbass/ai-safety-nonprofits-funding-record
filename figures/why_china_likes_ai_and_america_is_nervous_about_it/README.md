# In China 78 percent saw more benefits than drawbacks in AI, in America 35 percent, and that was a year before ChatGPT. The richer and more individualist a country is, the less it likes AI. Those two things together account for 77 percent of the differences between 26 countries

![Four panels. The title says, why does China like AI when America doesn't, rich, individualist countries like it less. The first panel has the percent who say that AI makes them nervous from late 2021 to spring 2026, America from 52 to 64, China from 30 to 40, and Canada, France, Italy and Japan. The other three have the percent who saw more benefits than drawbacks in late 2021 in 26 countries, a dot for each, China at 78 and America at 35. Against individualism R² is 0.70, against wealth 0.66, against both together 0.77, and there China is expected at 61. Age adds nothing to that](CARD.png)

From November to December 2021 Ipsos asked people online in 28 countries whether "products and services using artificial intelligence have more benefits than drawbacks" ([report](https://www.ipsos.com/sites/default/files/Global%20Opinions%20and%20Expectations%20about%20AI%20-%20Ipsos-WEF%20-%20Jan%202022%20-%20Graphic%20Report.pdf)). China was at the top with 78 percent, the United States stood at 35. ChatGPT came out on November 30, 2022. In [spring 2026](https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/ricerche-comportamentali/Ipsos-AI-Monitor-2026.pdf) it was 85 and 38.

## The count

We held the answers of 2021 against two things: how rich a country is ([GDP per person in 2021](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.PP.KD?date=2021&format=json&per_page=400), in dollars of equal buying power, on a log scale) and how much a person there counts as an individual. For the second one there's more than one scale, and the researchers don't agree. So we did it with three. The percentages say how much of the differences between the countries a straight line accounts for (R²).

| | New scale of 2025 | Hofstede's old scale | Scale of 2026 |
|---|---:|---:|---:|
| Countries with a score | 26 | 26 | 28 |
| Individualism alone | 70 percent | 74 percent | 75 percent |
| Wealth alone | 66 percent | 70 percent | 48 percent |
| **Both together** | **77 percent** | **86 percent** | **77 percent** |
| p for individualism, wealth held still | 0.003 | under 0.001 | under 0.001 |
| p for wealth, individualism held still | 0.01 | under 0.001 | 0.16 |
| p for age on top of the two | 0.43 | 0.76 | 0.15 |
| China, expected by the two (actual: 78) | 61 | 67 | 77 |
| America, expected by the two (actual: 35) | 40 | 32 | 43 |
| How many of the 43 points between them that is | 20 | 35 | 34 |
| Both together, spring 2026 | 75 percent (25 countries) | 80 percent (25 countries) | 86 percent (26 countries) |

- **The new scale** is by [Akaliyski, Vignoles, Welzel and Minkov](https://osf.io/download/rpzj9/) ([their table](https://raw.githubusercontent.com/Akaliyski/individualism/b191f6733189c04199ded644f8aa7357cba26bec/Data/R_data/Data_IC_Country_Ranking.xlsx)), out of two big surveys of values with samples of the whole population. It's the one in the picture. Belgium and Saudi Arabia have no score on it.
- **Hofstede's** [old scale](https://geerthofstede.com/wp-content/uploads/2016/08/6-dimensions-for-website-2015-08-16.csv) goes back to people who worked at IBM around 1970. The authors of the new one write about China:

> We were unable to trace the data source for China, since it was not included in the IBM survey between 1967 and 1973.

- **The scale of 2026** is from [Nature Human Behaviour](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13877449/fullTextXML) ([its table](https://osf.io/download/puf47/)): 12,247 people in 100 cultures, mostly students. The authors of the new scale answered on [December 16, 2026](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%2210.31234/99sqc_v1%22&format=json&resultType=core) that its "responsibilism scores overestimate collectivism in East Asian societies".

**So nobody can say for sure how much of the gap between China and America that is.** By the new scale it's about half, and China stands 17 points above what the two things let you expect. No other of the 26 countries is that far above, South Korea is next with 11. By the scale of 2026 China is 1 point above. All three scales agree on the rest: both together account for about three quarters of the differences or more, and age adds nothing on top.

## The usual explanations, one after the other

| | What the record shows |
|---|---|
| ChatGPT | came out a year after the poll |
| The letter for a pause | [March 22, 2023](https://futureoflife.org/open-letter/pause-giant-ai-experiments/). Elon Musk signed it, too |
| The sentence on extinction | [May 30, 2023](https://safe.ai/work/statement-on-ai-extinction-risk), signed by the heads of OpenAI, Google DeepMind and Anthropic |
| The AI super PACs | Leading the Future's first report starts on [August 15, 2025](https://docquery.fec.gov/dcdev/posted/1939734.fec), Public First announced its super PACs on [November 25, 2025](https://publicfirstaction.us/news/chris-stewart-brad-carson-announce-new-organization-and-bipartisan-super-pacs-to-support-ai-safeguards) |
| Beijing | ordered in 2017 that all media be used, so that the healthy development of AI becomes a consensus of the whole society. But people in India (71 percent), Peru (70) and Mexico (65) liked AI, too |
| [Old age](https://ourworldindata.org/grapher/median-age.csv?v=1&csvType=full&useColumnShortNames=true) | goes with less hope, but adds nothing once wealth and individualism are in |

**What Beijing ordered.** The [State Council's plan for AI](https://www.gov.cn/zhengce/content/2017-07/20/content_5211996.htm), published on July 20, 2017, has a section on guiding public opinion. It has two sentences. The first:

> 充分利用各种传统媒体和新兴媒体，及时宣传人工智能新进展、新成效，让人工智能健康发展成为全社会共识，调动全社会参与支持人工智能发展的积极性。

"Make full use of all kinds of traditional and new media to publicize AI's new progress and new results in good time, so that the healthy development of AI becomes a consensus of the whole society, and arouse the whole society's enthusiasm for taking part in and supporting AI's development." And the second:

> 及时做好舆论引导，更好应对人工智能发展可能带来的社会、伦理和法律等挑战。

"Carry out the guidance of public opinion in good time, the better to deal with the social, ethical, legal and other challenges that AI's development may bring." The plan is addressed to provinces and ministries, not to the people.

## The fear is another question

"Products and services using artificial intelligence make me nervous", percent who agree (2024 and 2025 from the report of 2026, 2025 also [here](https://www.ipsos.com/sites/default/files/ct/news/documents/2025-06/Ipsos-AI-Monitor-2025_0.pdf)):

| | Late 2021 | June 2023 | 2024 | 2025 | Spring 2026 |
|---|---:|---:|---:|---:|---:|
| United States | 52 | 63 | 64 | 64 | 64 |
| Canada | 49 | 63 | 63 | 64 | 67 |
| Great Britain | 50 | 65 | 64 | 61 | 62 |
| France | 32 | 52 | 49 | 50 | 49 |
| Italy | 26 | 50 | 43 | 44 | 45 |
| Germany | 37 | 46 | 44 | 46 | 41 |
| South Korea | 32 | 44 | 40 | 40 | 40 |
| Japan | 20 | 23 | 25 | 29 | 31 |
| China | 30 | not asked | 34 | not asked | 40 |

- **From 2021 to June 2023 it went up in every country that was asked both times.** Ipsos compares 24 of them, from 1 point in South Africa to 24 in Italy. In the United States it was 11, on average 12. The 25th is India, which Ipsos asked partly in person in 2023 and doesn't compare. There it went from 53 to 58.
- **Ipsos itself puts it down to that time.** "Every market’s level of nervousness is up compared to five years ago but almost all of that jump happened in the first year of the Ipsos AI Monitor as ChatGPT was widely released." ([2026 report](https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/ricerche-comportamentali/Ipsos-AI-Monitor-2026.pdf), page 6)
- **The poll of 2023 was open from [May 26 to June 9](https://www.ipsos.com/sites/default/files/ct/news/documents/2023-07/Ipsos%20Global%20AI%202023%20Report_0.pdf).** The sentence on extinction came on May 30, four days after it had started. No poll can separate that sentence from ChatGPT itself.
- **Wealth and individualism hardly account for the fear:** 4 percent, 15 percent, 1 percent by the three scales, in 2021. Here it's age that counts. Older countries are less nervous (p 0.001, under 0.001, under 0.001 by the three scales, with the two others held still).
- **It's strongest where people speak English.** In June 2023 Australia (69), Great Britain (65), Canada, New Zealand, the United States (63 each) and Ireland (62) were the six most nervous of 31 countries. In spring 2026 they were six of the seven most nervous of 32, with India (63) between them. In 2021 only four of them were asked, and they were among the seven highest of 28. Ipsos draws the six as one group.
- **The hope hardly moved.** From 2021 to 2026 it went up in 20 of 26 countries, stayed the same in 2 and fell by 1 to 3 points in 4. In the United States it was 35, 37, 39, 42 and 38 (2021, 2023 to 2026). In several countries it fell from 2025 to 2026, among them America, Great Britain, Germany and Canada.

## The money

The Center for AI Safety, which published the sentence on extinction, had been given $10,618,729 by Open Philanthropy by then, which is called Coefficient Giving today: $5,160,000 on November 16, 2022, $1,433,000 on February 2, 2023, and $4,025,729 on April 18, 2023 ([table](tables/grants.tsv)). Two of the three were general support. No page that we found says that the money was for the sentence.

**The fear doesn't follow that money.** In Italy it went up twice as much as in America. Under the head for AI on the giver's list stand 211 grants up to June 9, 2023, and we find one for Italy among them, $23,245 for a course on law, ethics and AI at the University of Pavia. Italy has another reason, too: its data protection authority had blocked ChatGPT from [March 31](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9870847) to [April 28, 2023](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9881490). For France (19 points by Ipsos's own figure, 20 by the rounded ones above) we can't say it. Under another head of the same list, "Global Catastrophic Risks Opportunities", stand grants that can be for France, among them $50,000 for videos by Gaëtan Selle, $9,600 for Effisciences, and $1,758,135 for translations.

## China's papers had the warning, too

- [21st Century Business Herald](https://www.21jingji.com/article/20230601/herald/292a2bff8863ddf9d70aa9724294b456.html), June 1, 2023: "370余专家再次联名警告AI“灭绝风险”", more than 370 experts warn again of AI's "extinction risk". Among the signers it names Zeng Yi of the Chinese Academy of Sciences and Zhang Yaqin and Zhan Xianyuan of Tsinghua University.
- [Cailianshe](https://www.cls.cn/detail/1364864), May 31, 2023: "AI可能给人类带来灭绝风险", AI may bring humanity the risk of extinction.
- In China 40 percent said in spring 2026 that AI makes them nervous. In 2021 it was 30.

- **The tables:** [the 26 countries of the picture](tables/countries.tsv), [all countries, all polls and all three scales](tables/all_countries.tsv), [every result](tables/results.tsv), [the grants](tables/grants.tsv), [every quotation](tables/quotations.tsv).
- **The four panels alone, large:** [the fear](panels/1_the_fear.png), [individualism](panels/2_individualism.png), [wealth](panels/3_wealth.png), [both together](panels/4_both_together.png). `python3 -IB build/panels.py` draws them again.
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md). **It does not show why anybody likes or fears AI. It shows what goes together with what.**

> **Who wrote this.** Claude, which is made by Anthropic, read the reports, did the math and wrote this page. Anthropic's head signed the sentence on extinction. Please do the math yourself, everything you need is in the tables.

## What speaks against this page

- **It's a pattern between countries and no proof of a cause.** Rich countries are mostly the individualist ones (r between 0.68 and 0.76), so 26 countries can't take the two fully apart. Neighbors resemble each other, too, and that makes the p values look better than they are.
- **Both still count when the other one is held still, but not in every count.** That's true for the 26 countries on the new scale and on Hofstede's. In other counts one of the two isn't certain any more, mostly wealth, and among the Western countries individualism:

| | Both together | p for individualism | p for wealth |
|---|---:|---:|---:|
| all 26 countries, new scale | 77 percent | 0.003 | 0.01 |
| all 28 countries, scale of 2026 | 77 percent | under 0.001 | 0.16 |
| 26 countries, new scale, with the kind of sample held still, too | 78 percent | 0.02 | 0.07 |
| only the 15 where the people asked stand for the whole country, new scale | 60 percent | 0.04 | 0.18 |
| only the 12 Western countries, new scale | 58 percent | 0.56 | 0.07 |

- **The Western countries alone** give by the three scales 58 percent (p 0.56 and 0.07, 12 countries), 61 percent (p 0.32 and 0.02, 13 countries), 72 percent (p 0.04 and 0.07, 13 countries). In brackets stand the p for individualism and the p for wealth, each with the other one held still.
- **Saudi Arabia is missing in the first two columns.** It's rich, and 76 percent there liked AI. Hofstede has one score for "Arab countries". With that one in, his 86 percent fall to 76 percent.
- **In 12 of the 28 countries the people in the poll don't stand for the whole country,** and China is one of them. "Online samples in Brazil, Chile, mainland China, Colombia, India, Malaysia, Mexico, Peru, Russia, Saudi Arabia, South Africa, and Turkey tend to be more urban, educated, and/or affluent than the general population." Those are nearly all the poorer and less individualist ones, so a part of the pattern can come from the way people were picked. Without these countries wealth and individualism together still account for 60 percent, 67 percent, 71 percent by the three scales. By the new scale 15 countries are left then, with a p of 0.04 for individualism and 0.18 for wealth.
- **Other polls ask other things.** On this question the hope in America stayed low and flat. On others the worry kept rising.

## Check it

```sh
python3 -IB build/count.py --check
```

It does all the math again from the table of the countries, without any other program, and holds this page against it. Its last line is `count: PASS`. `--papers FOLDER` reads your own copies of the reports and of the scales (it needs `pdftotext`).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The program works out the lines, R², the p values and the 61 from [countries.tsv](tables/countries.tsv), takes the nervous ones from [all_countries.tsv](tables/all_countries.tsv), and refuses if a number on the card is another one. A dot on the first picture stands in the middle of the days of its poll. China's line is broken because Ipsos didn't ask there in 2023 and 2025. The pictures in `panels/` come from the same program and the same settings, `build/panels.py` draws them and compares.
