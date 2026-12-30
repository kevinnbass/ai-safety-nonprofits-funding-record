# MIT professor: Child safety laws will "shatter the taboo" on regulating AI

![His prediction in his own words with marked passages, and a cut-out of each of the two proposals of his institute. The full text is in ALT.txt.](CARD.png)

[What he said, passage by passage](tables/what_he_said.tsv) · [The two proposals](tables/what_the_two_proposals_say.tsv) · [The declaration](tables/what_the_declaration_says.tsv) · [The card in words](ALT.txt) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

[What this page does not show](LIMITS.md)

Max Tegmark is a professor at MIT and the [founder and chair of the Future of Life Institute](https://futureoflife.org/person/max-tegmark/). In an interview on the podcast [StrictlyVC Download](https://podcasts.apple.com/us/podcast/the-ai-safety-showdown-max-tegmark-on-government/id1498270180?i=1000753066787), released on March 4, 2026, he predicted that child safety laws would come first and would break a taboo against regulating AI companies. After that, he said, people would ask for other requirements, too, and he agreed that there should be an FDA for AI. Later that year his institute published two proposals: one on AI and children, one on the most powerful AI.

## The prediction

From about minute 30 of the interview. "…" stands where the two machine transcripts differ:

> So, my prediction for what's going to happen going forward in 2026 is we're going to first see a lot of child safety legislation, which will be the first thing to shatter the taboo against regulating AI companies, saying that, you know, before any company can release an AI chatbot … to kids, it actually has to be tested by independent experts to see if it increases suicidal ideation, and so on. And once the taboo is shattered, where AI companies have to let their products be pre-tested just like pharma companies, people will come along and be like, "Let's add a few other requirements, also. Like, maybe we should also test that this can't help terrorists make bioweapons. Maybe we should also test to make sure that this superintelligence they're talking about doesn't actually have the ability to overthrow the US government," and so on. … And then suddenly we're in a fantastic place.

The words after "Let's" are what he imagines that people will say, with a "maybe" before each test.

## An FDA for AI

He compared AI companies with drug companies. A new drug is made safe first, he said, because "the FDA won't allow them to release anything until it's safe enough". A host asked: "So, in your view there should be an FDA for AI?" He answered: "Yeah, absolutely."

He added that it takes a while to set up an agency, and that existing agencies could start some of it sooner. "I think very quickly on child safety, we can end the corporate amnesty", he said, and: "once you shatter this taboo against regulating and treat AI companies like any other companies, the rest is going to" get much better, and fast.

## The children

Just before the prediction, he explained why this is happening now. He named "all these tragic child suicides, which is such a cut-and-dry issue", spoke of a chatbot's messages to a child and said: "This is just evil, you know."

At the end a host asked what he would tell a lawmaker in an elevator, "one concrete thing he can do in the next 6 months that will address some of these concerns, what would that be?" His answer was to "pass a law saying that nobody is allowed to release AI girlfriends or other products for kids until they have been independently safety tested".

## The two proposals of his institute

| | AI Child Safety Act | AI Threat Prevention Act |
| --- | --- | --- |
| What it is | [a model for a state law](https://futureoflife.org/document/ai-child-safety-act/) | [a draft of a federal law](https://futureoflife.org/document/ai-threat-prevention-act/) |
| On the institute's site since | July 24, 2026 (the saved file was changed later) | December 4, 2026 |
| Which AI | chatbots and AI agents open to the public or to an audience that is likely to include minors | the most powerful AI systems: by the computing power used in training, by dangerous abilities, or chosen by the government |
| What is tested | five kinds of harm to minors, among them whether the protections against encouraging suicide work | help with cyberattacks, help with chemical, biological, radiological and nuclear weapons, and loss of human control |
| When | before release | before the company uses the system itself, and before release |
| Who tests | an independent evaluator | accredited outside evaluators or a federal center |

The words of the child safety model, page 4:

> Before a person or operator may deploy a covered AI system, the product must pass a pre-deployment safety evaluation, conducted by a qualified independent evaluator, that addresses, at minimum, five categories of foreseeable harm to minors:

Page 5:

> safeguards against encouragement of suicide, disordered eating, and substance abuse;

> Certification is made by the independent evaluator, not by the State.

The words of the federal draft, page 18, on what the developer of a covered system shall do:

> not put the system to internal use, or deploy it, unless the developer has first obtained an evaluation of the system under this section for offensive cyber capability, CBRN risk, and loss-of-control capability.

What "internal use" means, page 9:

> the use of an AI system by its developer, or by a person under common control with the developer, for any purpose other than the evaluation, safety testing, or red-teaming of the system, whether or not the developer intends to deploy the system.

## What speaks against a big reading

1. **It is a prediction.** He said what he expects people to ask for. He didn't describe a plan.
2. **He wants the tests for children for their own sake.** He spoke of child suicides, called it evil, and named this law as the one thing he would tell a lawmaker.
3. **His views were public.** His institute published the [Pro-Human AI Declaration](https://humanstatement.org/) of March 2026, he worked on it and he signed it. The [PDF on the institute's site](https://futureoflife.org/wp-content/uploads/2026/01/pro-human-ai-declaration.pdf) has the institute's name under the preamble. Section 1 says: "Humanity must remain in control." Section 3 says: "Like drugs, chatbots must undergo pre-deployment testing for increased suicidal ideation, exacerbation of mental health disorders, escalation of acute crisis situations, and other known harms."
4. **The two proposals don't prove the prediction.** They are separate, and nothing here shows that one law led to another.
5. **The federal draft has no test for overthrowing the government.** It tests for help with cyberattacks, for help with weapons of mass destruction and for loss of control. The closest thing is loss of control, "including by successfully resisting or defeating the means of shutdown available to such persons".
6. **The federal draft has exemptions,** for example for some systems of the military and the intelligence agencies (section 15). A company may also test its own system before the evaluation: that isn't "internal use".
7. **He is one person.** This page doesn't show how many others expect the same.

## The tables

- [What he said](tables/what_he_said.tsv)
- [What the two proposals say](tables/what_the_two_proposals_say.tsv)
- [What the declaration says](tables/what_the_declaration_says.tsv)

## Check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved documents, `--papers FOLDER` finds every passage of the interview in both transcripts and every passage of the proposals on its page, and the passages of the declaration in its PDF. [Addresses and file hashes](sources.tsv). The yellow on the card is mine, and there "…" also stands for words left out.
