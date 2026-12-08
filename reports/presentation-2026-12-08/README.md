# Presentation preparation package — December 8, 2026

This English package replaces the December 7 presentation plan as the description of the current system. It prepares content for slides and speaking; it does not create or modify a slide deck.

Read in this order:

1. [Integrated project brief](AGENTIC_AI_PRESENTATION_BRIEF.md): the original system, risks, common improvements, current mandatory-agent policy, evidence and limitations.
2. [Timed slide plan and speaking script](SLIDE_PLAN_AND_SCRIPT.md): twelve slides, 9 minutes 15 seconds, with 45 seconds of buffer.
3. [One-slide generation prompts](ONE_SLIDE_GENERATION_PROMPTS.md): twelve independent prompts with exact visible copy and layout instructions.
4. [Evaluation case guide](EVALUATION_CASE_GUIDE.md): all twenty request types, difficulty, expected behavior and six-company outcomes across the two versions.
5. [Approved data](PRESENTATION_DATA.json) and [120 paired case rows](MAIN_VS_FINAL_CASES.csv): inspectable numerical support.

Only two versions are presented:

- **Main**: original committed main, 5d9b8c6.
- **Final**: codex/mandatory-agent-review, final commit 08ebc5e. Production source used in the live run is a7ec754; the final commit adds tests and reports without changing that production source.

Both versions have 120 recorded requests. Main has 85 correct closures; Final has 120: 78 correct answers and 42 correct abstentions. Final uses Planner 6, Verifier 120 and Corrector 6 calls, totaling 132 versus Main’s 157. Every company has 13 Final correct answers and 7 correct abstentions. These are known regression cases, not a universal accuracy claim. Recorded Final runtime is higher, so the narrative emphasizes completion, traceability and controlled recovery rather than overall speed.

No inference is rerun to prepare these documents. The original presentation files remain unchanged. A separate controlled Walmart revenue-basis challenge is explicitly excluded from the primary 120-request totals. Historical smoke failures and development experiments are not relabeled as primary benchmark failures.

The visual reference remains the supplied [midterm deck](https://docs.google.com/presentation/d/1I3MxFN58C3fUSBWAPH3-cs8gFEL-ht1zgmSvY6WSYVY/edit?usp=sharing): white background, navy headings, teal connections and clear technical diagrams. Borrow its visual language, not its historical numbers or dates.
