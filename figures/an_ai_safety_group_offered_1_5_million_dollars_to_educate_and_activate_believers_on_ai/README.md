# An AI safety group offered $1.5 million to "educate and activate" believers

![Four items cut out of the call, with the key words marked: new religious organizations committed to educating and activating specific religious communities; movement-building and community organization professionals; social media campaigns; research to educate and activate them. Beside them, up to $1.5 million on offer and $1,560,276 recommended for 16 projects. Below, six projects as bars, from the Gospel Coalition with $200,000 to Project Imago Dei with $47,500, and the other ten with their amounts.](CARD.png)

In December 2025 the Future of Life Institute [offered up to $1.5 million](https://futureoflife.org/grant-program/rfp-on-religious-projects/) for religious projects on AI. One thing the money could buy: "even new religious organizations committed to educating and activating specific religious communities on AI issues". It then recommended $1,560,276 for 16 projects.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The institute is the group that [launched a call for a prohibition on superintelligence](https://futureoflife.org/press-release/prominent-scientists-faith-leaders-policymakers-and-artists-call-for-a-prohibition-on-superintelligence/), which is AI that beats all humans at most tasks.

## What the money could buy

The call has a list of seven uses. These four are on the card, word for word:

> Funding for specific new religious initiatives or even new religious organizations committed to educating and activating specific religious communities on AI issues

> Recruitment of movement-building and community organization professionals to supercharge efforts

> Planning and executing events, social media campaigns and other communications activities to engage particular religious leaders and communities

> Conducting and disseminating research into the impacts of AI on specific religious communities to educate and activate them

"Educate and activate" stands in the last of them, on research about religious communities. The first says "educating and activating".

The call also says why religious leaders need it. They "remain largely under-informed and unequipped to meet the needs, and represent the newly applied beliefs, of their communities". And it says who comes first: "proposals will be prioritized based on the ability to demonstrate impact within one year".

## The six projects in the post

| Project | Recommended | Words of the institute's summary |
| --- | ---: | --- |
| The Gospel Coalition, an evangelical website | $200,000 | "ministry leader training sessions" |
| Greek Orthodox Archdiocese of America | $105,000 | "education and formation for the faithful" |
| New Polity, Catholic media | $100,000 | "unite Catholics opposed to inhuman powerful AI" |
| Sinai and Synapses, Reform Jewish | $100,000 | "inform rabbis on AI" |
| Wheaton College | $55,000 | "educate pastors on the spiritual and psychological dangers of social AI" |
| Project Imago Dei | $47,500 | "educate evangelical Christian churches in the US about AI" |

Together $607,500.

## The other ten

| Project | Recommended | Words of the institute's summary |
| --- | ---: | --- |
| Impact Academy | $201,105 | "reflecting the perspectives of Hinduism and Indian spirituality" |
| MOUATANA | $128,970 | "A coalition of Islamic scholars from across the Middle East and North Africa" |
| Faith Matters | $125,000 | "a Utah-based faith-informed initiative" |
| University of Ljubljana | $100,050 | "help Catholic leaders understand AI technological developments" |
| World Council of Churches | $100,000 | "around 350 Christian churches from over 120 countries" |
| ILINA Project | $90,671 | "engaging religious leaders from Christianity and Islam" |
| American Shield | $56,980 | "Presbyterian and other Christian clergy, theologians, and church congregations in the United States" |
| Facta est Lux | $50,000 | "Eastern Orthodox scholars" |
| IBA Karachi | $50,000 | "bridge traditional Islamic knowledge with contemporary technological insights" |
| Lausanne Movement | $50,000 | "engage evangelical Christian leadership" |

Together $952,776.

## A talk about why Christians matter

Project Imago Dei, one of the 16, was billed for a talk in San Francisco on August 1, 2026. The venue calls itself "a gathering place for startups & EAs". EAs are effective altruists. [The event page](https://luma.com/zkxe2fil) says:

> Christians are the single largest cultural common denominator in American politics

It speaks of "how to shape safety communication that lands outside the safety community".

[Another page of the institute](https://futureoflife.org/project/traditional-religions-on-ai-futures/) says of the world's religions: "They have unmatched experience and reach in organising communities".

## What speaks against a big reading

1. **The institute says that each religion decides on its red lines.** "It is obviously up to each group to decide what their red lines are". But a proposal had to have some: "we require project proposals to identify moral principles in the form of red lines that must not be crossed".
2. **The people of Project Imago Dei are Christians with questions of their own.** "As Christians, we look to the eternal truth of God's word as our supreme guiding light" ([their website](https://projectimagodei.org/)).
3. **The call and its results are public.** The institute prints every project and every amount. Project Imago Dei names the institute among its partners on its home page.
4. **The money has limits.** "Recipients may not use this funding for lobbying, as defined in US law, or to support political candidates; nor can they employ it for the advocacy of positions unrelated to AI".
5. **Offered and recommended isn't paid.** The call said "up to $1.5m in total". The page gives the amounts recommended, and no document here shows a payment.
6. **The institute says that it wants to hear religions, too.** Its aim is to "support religious groups to voice their faith-specific concerns and hopes for a world with AI".
7. **The prohibition has an end.** It is meant to last "until the technology is reliably safe and controllable, and has public buy-in".
8. **Not all of it is about American churches.** Among the 16 are a Hindu project in India, Islamic scholars in the Middle East and North Africa, and a network of about 350 churches in over 120 countries.

## The tables

- [Every quotation, with who says it, the document, its address and its day](tables/quotations.tsv)
- [All 16 projects with their amounts and the words of their summaries](tables/projects_16.tsv)
- [What was counted, and by which rule](tables/counted.tsv)
- [The five documents with their addresses and hashes](sources.tsv)

## Check it

Open the call and add up the 16 amounts. For the card and the tables you need Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. If you saved the five documents under the file names in [sources.tsv](sources.tsv), `--papers FOLDER` finds every quotation in them and counts again. The items on the card are cut out of the saved page, drawn in a plain font. The marks are ours.
