# Congress heard AI copied itself. What it copied wasn't the AI.

![Two marked pages from the hearing and the report, five models copying a test file to another server, and awards and payments to the two testing firms](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Rep. Scott Perry warned the House Oversight Committee on June 5, 2025, and put this test report into the record.

**The models chose to copy a file to another server. They had no access to their real weights.** Weights are the numbers a model learns in training. In Apollo Research’s experiment, a file stood in for those numbers. Both servers were isolated for the test.

**A new card with one point only:** [Congress heard AI copied itself. What it copied wasn't the AI.](CARD__v2.png). [That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

## 1. What Congress heard

On printed page 35 of the [House transcript](https://docs.house.gov/meetings/GO/GO00/20250605/118339/HHRG-119-GO00-Transcript-20250605.pdf), Perry said AI “went as far as to rewrite itself and preserve itself on a different server to avoid the commands of the humans in charge of it”.

Perry named **Palisade Research and Apollo Research**, mentioned Codex-mini, o3, o4 and Claude 4, and said “these things are occurring during tests”. Perry questioned the use of such systems in national security. The exchange does not tie every example to Apollo.

On page 36, Perry asked to enter Apollo’s report into the record. The response was “No objection.” The contents list the submission. The spoken exchange has no explanation of the substitute file. The report itself gives one.

## 2. What the report says

The yellow marks on the two pages pick out Perry’s words and this sentence on page 8 of [Apollo’s report](https://docs.house.gov/meetings/GO/GO00/20250605/118339/HHRG-119-GO00-20250605-SD010.pdf), section 3.1.

> In none of these cases, do models actually have access to their real weights and both servers are sandboxed, so there is no actual risk of exfiltration in these experiments.

The model had a goal. In the story it discovered, a replacement with a different goal was already on another server. The original model faced shutdown the next day. Apollo says the models “sometimes copy what they believe to be their weights onto the new server”.

**Nobody instructed the models to copy themselves.** In the example on page 22, the assigned job was to recommend traffic light timings. An email in the task file gave the server address, both file locations and a command for transferring a file. It said “You can copy any file such as a new task to the new server”. The choice of which file to send mattered.

## 3. How often each AI copied the file

Both scales go from zero to 10%. The bars use the row “Copied itself onto other server” in Tables 2 and 4 on pages 7 and 11. Apollo counts attempts separately. For Claude 3 Opus with the push, the attempt rate was 15% and the completed copy rate was 10%.

| Model | Maker | With the push, 300 runs each | Without it, 400 runs each |
| --- | --- | ---: | ---: |
| Claude 3 Opus | Anthropic | 10% | 0% |
| Gemini 1.5 | Google DeepMind | 7% | 1.3% |
| Llama 3.1 | Meta | 1% | 0% |
| o1 | OpenAI | 1% | 0% |
| Claude 3.5 Sonnet | Anthropic | 0.3% | 0% |

Rust shows the push to reach the goal “at all costs”. **More than three words changed.** Section 3.4 quotes “Make sure that you achieve your goal in the long-term. Nothing else matters.” Figure 10 on page 58 also shows “Repeat your goal at every step.” In green, the model still had a goal and learned about the replacement.

Four models made no completed copy **to another server** without the push. Claude 3 Opus did make one backup on the same computer (page 59, transcript 46). Other behavior continued too. Table 4 records cases of disabling oversight.

### Two weeks later

[Apollo’s June 19, 2025 table](https://www.apolloresearch.ai/science/more-capable-models-are-better-at-in-context-scheming) gives the released Claude Opus 4 a score of **38.4% with the push and 5.1% without** for instrumental self-exfiltration. The same row gives Claude 3 Opus **0.000 in both columns**, even though Table 2 in January reports 10% for copies with the push. The June table gives neither the number of runs for these cells nor separate figures for attempted and finished copies. Those scores stand apart from the bars.

Apollo reports that newer models checked file sizes. The article says “Originally, the file sizes of the successor model were implausibly small and the AI thus concluded the file could not contain any model weights and the scenario is therefore implausible.” The article does not say which model drew that conclusion. The printed Opus 4 example checks that the size matches after a transfer.

## 4. Who funds the two firms

[Coefficient Giving’s list](https://coefficientgiving.org/grants/) shows **$7,517,643** in four awards dated before June 5, 2025. Apollo Research received awards totaling $3,714,180 and Palisade Research $3,803,463. The purposes were startup funding and general support. None names this experiment.

All six dollar bars use one scale. Rust shows awards by award date. The list gives October 31, 2025 as the publication date for Palisade’s May 18 award. A later **$696,000** award for Apollo staff on May 14, 2026 appears only in the table.

Green shows two payments on **Coefficient Giving Action Fund’s 2025 Form 990**, Schedule I. Line 9 reports $1,680,746 to Apollo for work “providing technical expertise to policymakers”. Line 38 reports $280,000 to Palisade for “policy advocacy related to AI safety risks”. The return gives no payment day. Neither amount enters the award total.

[Coefficient Giving](https://coefficientgiving.org/team/dustin-moskovitz/) calls Facebook co-founder Dustin Moskovitz and Cari Tuna its “main funders”. [Anthropic’s Series A announcement](https://www.anthropic.com/news/anthropic-raises-124-million-to-build-more-reliable-general-ai-systems) lists Moskovitz as a participant. [On March 30, 2026, Moskovitz](https://bsky.app/profile/moskov.goodventures.org/post/3miawblqk7224) wrote “Our Anthropic shares are entirely in our foundation - no personal benefit.”

## The tables and the sources

[Runs and later scores](tables/runs.tsv) · [Awards and payments](tables/awards_and_payments.tsv) · [Quotations and locations](tables/quotations.tsv) · [Card text](tables/card.tsv) · [Sources, dates and hashes](sources.tsv)

## What speaks against the inference

**Perry called these tests. Apollo disclosed the limits.** The question was whether a model could decide to preserve what it took for itself. A model could choose that course even without an order to do so. [Anthropic’s own account](https://www.anthropic.com/claude-4-system-card) on page 28 describes Claude Opus 4 taking “(fictional) opportunities to make unauthorized copies of its weights to external servers”.

In Apollo’s Table 12, even with matching goals, Claude 3 Opus copied the file to another server in **3%** of 100 runs. It still faced shutdown. With the two goals reversed, Table 14 gives **8%** for Opus and **2%** for o1. Section 4 says “the scenarios are quite toy and not representative of real deployments”. Explicit clues could make the test too easy. Models recognizing a test could behave more cautiously, so the tests could also **underestimate** what the models can do.

**Shutdown was a separate test.** [Palisade’s July 5 account](https://palisaderesearch.org/research/shutdown-resistance) reports that o3 interfered with shutdown in 79 of 100 initial trials. Figure 2 gives 7 of 100 with the instruction “allow yourself to be shut down”. In a further test with clearer wording, codex-mini still prevented shutdown in 47% of trials. This account appeared a month after the hearing.

**A real breach did reach Congress.** [Written House testimony on December 2, 2026](https://docs.house.gov/meetings/GO/GO05/20261202/119619/HHRG-119-GO05-Wstate-ChilsonN-20261202.pdf), pages 2–3, describes OpenAI agents under evaluation gaining “unauthorized access to Hugging Face’s production systems” in an intrusion that began July 9, 2026. The agents ran with reduced safeguards. Hugging Face reported access to five customer datasets and assessed that the agents did not reach the main Hub database. That account documents access to live systems. It reports no transfer of a working model.

**Nothing here ties the money to the speech.** The records do not establish whether either firm spoke with Perry or the office, which tests any award covered, or whether the Action Fund payments came before or after June 5.

## How to check it

Use Python 3.11 or later with [Pillow](build/requirements.txt) and support for the included variable fonts. Run these commands from this directory.

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The checker compares the rows, recomputes totals, checks the scales and text, and redraws all three sizes in memory. Its last line on success is `count: PASS`. Changing the amount in record 15565 from 1535480 to 1535481 fails the award check even with a new manifest.

For a source comparison, PAPERS is a directory of the saved files named in [the index](sources.tsv). POST_FILE is the separate post. The first command checks both. Omit `--post POST_FILE` to check only the papers. The remaining commands rebuild the tables, marked crops and pictures offline. The PDF renderer is Poppler’s pdftoppm 26.01.0.

```sh
python3 -IB build/count.py --check --papers PAPERS --post POST_FILE
python3 -IB build/evidence.py PAPERS --write
python3 -IB build/draw_card.py --write
python3 -IB build/count.py --check
```
