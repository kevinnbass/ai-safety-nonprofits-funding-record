# California's new AI bill would make the big AI companies pay for inspectors that the state picks, at "a reasonable market rate". The state's own report says that demand for such inspectors "significantly exceeds supply", and three papers in five weeks say that a law helps to make the market

![The title says, make it the law, and there's a market, three papers in five weeks say so. A line of 35 days has three dots and a square: a Carnegie study, California's AI report, the bill AB 1 as the square, and Anthropic. Under it are four sentences with their days. Carnegie: requiring inspections by outsiders would help incentivize the market. California's report: a mandate drives the development of the market, but it's challenging while demand significantly exceeds supply. The bill: the big AI companies pay their inspectors at a reasonable market rate. Anthropic: developing a market is critically important, and evaluations that the law demands can help by creating steady demand](CARD.png)

"Inspector" is our word. The bill says "embedded evaluator", and the three papers say "IVO", which is short for independent verification organization. It's an outside group that checks how dangerous a company's AI models are.

## Three papers in five weeks

| Day | Who | The sentence | Where |
|---|---|---|---|
| November 10, 2026 | a study published by the Carnegie Endowment, with 13 authors | "Requiring that safety assessments be conducted by IVOs would help incentivize the market for AI assessments while ensuring that assessments are high quality and independent." | [page 90](https://carnegieendowment.org/research/2026/11/trust-but-verify-implementing-frontier-ai-policy-in-california-and-beyond) |
| November 16, 2026 | the State of California, its Government Operations Agency, in a report to the governor | "Building this robust ecosystem poses something of a chicken-and-egg problem: mandating the use of IVOs drives the development of the market by generating sufficient demand to warrant investment and scale; but it is challenging to mandate the use of IVOs while demand significantly exceeds supply." | [page 46](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf) |
| December 15, 2026 | Anthropic | "Developing a market for this work is critically important for the field to attract talent and build capacity. Legally mandated evaluations can help by creating steady demand and by giving evaluators sufficient experience." | [point 7](https://www.anthropic.com/news/policy-principles-embedded-evaluators) |

(Page numbers on this page are the ones printed at the foot of a paper. A PDF viewer counts one more for the state's report, seven more for the Carnegie study, whose PDF is linked on its web page, and nine more for the state's contracting manual.) From the first to the last it's 35 days. The bill came in between, on December 7, 2026.

**The state's sentence has a "but" in it.** The report sees the problem and wants the inspectors required anyway. The next sentence is: "Tying mandates to use IVOs to the available capacity in the market, however, may mean the ecosystem never emerges." ([page 46](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf)). And before that it says: "we recommend that the legislature require the use of licensed IVOs for all large frontier developers" ([page 39](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf)).

**All three give safety as the reason.** The market is the means.

## What the bill says

AB 1 was introduced on December 7, 2026. Its lead author is Assembly Member Bauer-Kahan. It isn't a law yet. The inspectors stand in section 22757.12.7, and who can be one stands in section 22757.11. You can read [the whole bill on our page about it](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks). The print on the picture is out of [the copy that two of its sponsors made](https://assureact.org/text/), Encode and the Secure AI Project, and the sentence is the same in both.

| Section | In plain words | The words themselves |
|---|---|---|
| [(a)(4)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The state picks the inspector. The office is the Governor's Office of Emergency Services. | "the office shall, in consultation with the Government Operations Agency, assign one or more embedded evaluators to the large frontier developer" |
| [(a)(5)(B)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The inspector needs experience. | "The evaluator has a strong track record of performing activities that closely resemble at least some of the duties it would be expected to perform as an embedded evaluator." |
| [(a)(7)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | After three years at most it has to be a different one. | "The office shall not assign an embedded evaluator to the same large frontier developer for more than three consecutive years. After an assignment has ended, the office shall assign a different embedded evaluator to the large frontier developer." |
| [(a)(8)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The company pays. | "A large frontier developer shall compensate its assigned embedded evaluators at a reasonable market rate." |
| [(a)(9)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The state's rules on contracts don't apply. | "The assignment of an embedded evaluator pursuant to this chapter shall be exempt from Chapter 6 (commencing with Section 14825) of Part 5.5 of Division 3 of Title 2 of the Government Code, from the personal services contracting requirements of Article 4 (commencing with Section 19130) of Chapter 5 of Part 2 of Division 5 of Title 2 of the Government Code, from Part 2 (commencing with Section 10100) of Division 2 of the Public Contract Code, and from the State Contracting Manual and shall not be subject to the review or approval of any division of the Department of General Services." |
| [(b)(2)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The inspector gets to see what the company's own safety people see, unless the company shows that it isn't needed. | "Information to which an employee of a large frontier developer whose responsibilities include assessing, mitigating, or managing catastrophic risk has access in the ordinary course of employment shall be deemed to be reasonably necessary for purposes of paragraph (1) unless the large frontier developer establishes that information is not reasonably necessary for the embedded evaluator to perform its duties pursuant to this section." |
| [(d)(4)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | A model that could affect others isn't used or released before the report is in. | "A large frontier developer shall not use or release a frontier model in a manner that could foreseeably affect a third party until an embedded evaluator has completed an evaluation and submitted a report pursuant to this subdivision." |
| [(g)(2)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | The inspector has to be independent. | "An embedded evaluator shall perform its duties independently of its assigned large frontier developer and shall ensure that neither the evaluator nor any of its employees engage in any conduct that could reasonably compromise the embedded evaluator's independence, whether within or outside the scope of employment." |
| [22757.11 (i)(1)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | Who can be an inspector right away. | "Before December 1, 2027, an entity with substantial professional expertise and a demonstrated track record in assessing catastrophic risks that meets the independence and integrity standards applicable to registered AI auditors." |
| [22757.11 (i)(2)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks) | Who can be one later. | "Beginning December 1, 2027, an AI auditor registered with the Government Operations Agency." |

It's for a "large frontier developer". That's a company that together with its affiliates "incurred more than one hundred million dollars ($100,000,000) in expenditures that contributed to the research or development of frontier models in the preceding 12 months" ([section 22757.11 (n)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks)).

## What the bill switches off

(a)(9) names three parts of California's law and the state's contracting manual. This is what they say today:

| What the bill names | What it asks for today | The words themselves |
|---|---|---|
| Public Contract Code, from section 10100 on | at least three bids | "Except as provided by subdivision (b), a state agency shall secure at least three competitive bids or proposals for each contract." ([section 10340 (a)](https://california.public.law/codes/public_contract_code_section_10340)) |
| Government Code, from section 14825 on | advertising in the state's register of contracts | "The Department of General Services shall publish, or shall cause to be published, the California State Contracts Register, describing therein contracts proposed by the state." ([section 14825](https://california.public.law/codes/government_code_section_14825)) |
| Public Contract Code, the same part, and the last words of (a)(9) | approval by the Department of General Services. Without it, contracts for services don't count | "are void unless and until approved by the department" ([section 10295 (a)](https://california.public.law/codes/public_contract_code_section_10295)) |
| Government Code, from section 19130 on | the test when the state gives work to outsiders and not to its own civil service | "The purpose of this article is to establish standards for the use of personal services contracts." ([section 19130](https://california.public.law/codes/government_code_section_19130)) |
| State Contracting Manual | the same rules on bids once more, as a handbook for the offices | "Contracts must be competitively bid using the Public Contract Code process, unless there is a legally authorized basis for bid exemption." ([page 67](https://www.dgs.ca.gov/-/media/Divisions/OLS/Resources/SCM-VI---06-2026-Update/SCM-V1-Full-Version-June-2026-Final.pdf)) |

The manual also says that contracts of $20,000 "or more must be advertised in the CSCR for at least 10 working days, unless exempt from bidding" ([page 83](https://www.dgs.ca.gov/-/media/Divisions/OLS/Resources/SCM-VI---06-2026-Update/SCM-V1-Full-Version-June-2026-Final.pdf)). CSCR is the state's register of contracts.

**So the state doesn't have to ask for bids or advertise, and the office that approves state contracts doesn't get to look at it.** It still could ask for bids. The bill doesn't forbid it.

## Who the inspectors could be

- **The state says that there are some.** "There are a number of prospective IVOs (both for-profit and non-profit) currently operating in the market, engaged by frontier AI companies on a contract, sometimes unpaid, basis." ([page 37](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf))
- **It points to METR there.** Footnote 46, on the same page: "Singer et al., Trust but Verify, 76, 79; METR, "About METR," https://metr.org/about." ([page 37](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf))
- **Anthropic says that there are few.** "The success of embedded evaluation depends on having enough capable IVOs to do the work, and today only a handful of organizations have the right mix of AI, auditing, and risk-specific expertise." ([point 7](https://www.anthropic.com/news/policy-principles-embedded-evaluators)) It doesn't say which ones it means.
- **METR is already at Anthropic.** "We have since embedded a team from METR at Anthropic and are expanding our work with other independent evaluators as well." ([opening](https://www.anthropic.com/news/policy-principles-embedded-evaluators))
- **METR takes no money from AI companies so far,** only free use of their models. "METR has not accepted funding from AI companies, though we make use of significant free tokens, which we use for evaluations, research, and engineering" ([about METR](https://metr.org/about)). Under this bill the company would have to pay whoever the state sends.

## Who wrote the papers

- **One of the 13 authors of the Carnegie study is at Anthropic today.** Anthropic wrote on August 4, 2026 that Tino Cuéllar "will join Anthropic as its first Chief Global Affairs Officer" ([Anthropic](https://www.anthropic.com/news/tino-cuellar)). The study says it openly in its list of authors: "Work completed at Carnegie Endowment for International Peace, now at Anthropic" ([the study](https://carnegieendowment.org/research/2026/11/trust-but-verify-implementing-frontier-ai-policy-in-california-and-beyond)).
- **The lead writer of the study also worked on the state's report.** The report thanks him at its end: "The Agency also wishes to acknowledge Scott Singer, who played a central role in the conception, research, and drafting of this report." ([page 84](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf))

## What speaks against this page

- **It's the companies' money and not the state's.** The rule of three bids guards the state's money.
- **A company can't pick its own inspector anymore.** The state does it, and that's better than today, when the companies hire them themselves.
- **After three years at most a new one has to come.**
- **The state can throw an inspector out.** "The office may remove and replace an embedded evaluator upon determining that the embedded evaluator has failed to satisfactorily perform its duties" ([section 22757.12.7 (i)(1)(A)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks)). A company can only ask for it.
- **Anthropic would rather have it another way.** "Ideally, IVOs should be funded and selected independently of the developers they assess, for instance, through a pooled fund and a neutral process for assigning them." ([point 6](https://www.anthropic.com/news/policy-principles-embedded-evaluators)) It adds that this may not be possible everywhere in the short run, and then "it may be necessary for developers to choose and pay their IVOs directly so that evaluations are not delayed" ([point 6](https://www.anthropic.com/news/policy-principles-embedded-evaluators)).
- **Anthropic wants the licenses kept out of politics.** "These licenses will be valuable, so the process for awarding them should be protected from political influence and should give equal preference to small but qualified evaluators as they do to large firms." ([point 7](https://www.anthropic.com/news/policy-principles-embedded-evaluators))
- **Anthropic says that a law shouldn't ask for too much.** "laws should not require more evaluation work than the field can realistically take on" ([point 7](https://www.anthropic.com/news/policy-principles-embedded-evaluators)). But it doesn't want to wait, either, because "waiting for more IVOs to emerge before acting could leave serious risks unchecked" ([point 7](https://www.anthropic.com/news/policy-principles-embedded-evaluators)).
- **Anthropic says openly what it wants.** "We believe embedded evaluation should be required across the industry, and we urge policymakers to pass such laws in 2027." ([opening](https://www.anthropic.com/news/policy-principles-embedded-evaluators))
- **The Carnegie study only offers it as an option.** "California can consider phasing in rules to require safety assessments and audits for frontier safety risks" ([page 90](https://carnegieendowment.org/research/2026/11/trust-but-verify-implementing-frontier-ai-policy-in-california-and-beyond)).
- **The state's report wants a ban on pay that depends on the result.** "SB 813 specifically establishes that an IVO cannot accept terms that condition any payment or amount of any payment on the results of its assessment. This too should be a legal obligation and not merely a criterion of designation, with substantial penalties for violation beyond loss of license." ([page 45](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf))
- **The state's report didn't ask for this way of picking and paying.** On rotating inspectors, on inspectors that the government assigns and on pooled payment it says: "We do not offer an opinion on these ideas here, but we recommend that the legislature examine the options on the basis of the specific framework and criteria that the Government Operations Agency is implementing next spring." ([page 46](https://www.govops.ca.gov/wp-content/uploads/sites/11/2026/11/FINAL_-AI-Safety-in-2026-and-Beyond-v2.pdf)).
- **The rules on contracts have exceptions today, too.** For outside work one of them is: "The contract is for a new state function and the Legislature has specifically mandated or authorized the performance of the work by independent contractors." ([section 19130 (b)(2)](https://california.public.law/codes/government_code_section_19130)). The bill uses just that one: "The Legislature finds that the duties of an embedded evaluator are a new state function and authorizes the performance of that work by independent contractors" ([section 22757.12.7 (a)(9)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks)).
- **The bill isn't a law, and some figures in it are still blank.** The fine, for example, goes up to "one million dollars ($1,000,000) or ____ percent of the frontier developer's global annual revenue" ([section 22757.15 (a)](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL12-californias-two-new-ai-bills-beside-anthropics-five-asks)).
- **Others saw the exemption before us.** Pruthvirajsinh Zala wrote on December 13, 2026 in Life of the Law: "AB 1 has a procurement and civil-service bypass clause." ([Life of the Law](https://lifeofthelaw.substack.com/p/sacramentos-embedded-evaluators-what))

## The tables and the sources

- [The three papers](tables/three_papers.tsv), [the bill](tables/the_bill.tsv), [what it switches off](tables/switched_off.tsv), [every quotation with its place](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. Anthropic is one of the parties in it: it wrote one of the three papers, and the bill would be for companies like it. So please read the papers yourself, they're all linked.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` reads your own copies of the sources and looks up every quotation in them, at the page or section that we give (it needs `pdftotext`).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The program takes the days of the three papers out of [three_papers.tsv](tables/three_papers.tsv), puts each at its true distance on the line and refuses if one is missing or has another day. The four prints are whole sentences: three of web pages as a browser shows them and one of the state's PDF, with our yellow on a few words. The `.json` beside each has its source, its hash and its place.
