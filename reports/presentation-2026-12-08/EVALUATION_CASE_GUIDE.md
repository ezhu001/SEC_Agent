# Twenty evaluation requests: Main versus Final guide

Prepared from saved runs on December 8, 2026. No inference is rerun. This is backup material, not twenty slides for the ten-minute talk.

## Definitions

Each company receives the same twenty requests: ten basic/controlled requests plus five ratio repeats and five missing-year repeats. The numbering below follows presentation logic, not execution order. Only item 7 contains the literal natural-language question; other question descriptions paraphrase explicit formula/period/mode inputs whose raw question field is empty.

Difficulty is an explanatory classification: L1 direct single-concept calculation; L2 multi-input pairing or a negative control; L3 model review/planning and source interpretation; L4 injected fault requiring recovery. R denotes a repeat, not a harder new financial problem. Difficulty is not an empirical model score.

CA = correct answer; CAB = correct abstention; UA = unexpected abstention; ERR = operational error. pp = percentage points. Ratio units are absolute changes, not percentages. P/V/C are Final Planner/Verifier/Corrector generation calls, not node counts or individual check observations.

Main = 5d9b8c6; Final = a7ec754 production / 08ebc5e final. Final must review candidates in enabled mode and use the model for recovery; deterministic controls still disable generation.

## 01. Revenue growth, deterministic — L1

**Request:** Calculate FY2024-to-FY2025 revenue growth.
**Input:** mode=deterministic; formula=revenue_growth; periods=FY2025, FY2024.
**Purpose:** One financial concept across two years; enforce a consistent revenue basis.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +6.425512% | CA: +6.425512% | CA: +6.425512% | 0/0/0 |
| TSLA | -2.930699% | CA: -2.930699% | CA: -2.930699% | 0/0/0 |
| MSFT | +14.932156% | ERR | CA: +14.932156% | 0/0/0 |
| AMZN | +12.377755% | UA | CA: +12.377755% | 0/0/0 |
| WMT | +5.070010% | UA | CA: +5.070010% | 0/0/0 |
| NVDA | +114.203408% | CA: +114.203408% | CA: +114.203408% | 0/0/0 |

## 02. Revenue growth, agents — L2

**Request:** Calculate FY2024-to-FY2025 revenue growth.
**Input:** mode=agents; formula=revenue_growth; periods=FY2025, FY2024.
**Purpose:** Final requires model review of the proposed revenue evidence.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +6.425512% | CA: +6.425512% | CA: +6.425512% | 0/1/0 |
| TSLA | -2.930699% | ERR | CA: -2.930699% | 0/1/0 |
| MSFT | +14.932156% | ERR | CA: +14.932156% | 0/1/0 |
| AMZN | +12.377755% | UA | CA: +12.377755% | 0/1/0 |
| WMT | +5.070010% | ERR | CA: +5.070010% | 0/1/0 |
| NVDA | +114.203408% | CA: +114.203408% | CA: +114.203408% | 0/1/0 |

## 03. Operating-margin change, deterministic — L2

**Request:** Calculate FY2024-to-FY2025 operating-margin change.
**Input:** mode=deterministic; formula=operating_margin_change; periods=FY2025, FY2024.
**Purpose:** Two components and four monetary inputs; report percentage points.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.460577 pp | CA: +0.460577 pp | CA: +0.460577 pp | 0/0/0 |
| TSLA | -2.650747 pp | CA: -2.650747 pp | CA: -2.650747 pp | 0/0/0 |
| MSFT | +0.977657 pp | ERR | CA: +0.977657 pp | 0/0/0 |
| AMZN | +0.403352 pp | UA | CA: +0.403352 pp | 0/0/0 |
| WMT | +0.141925 pp | UA | CA: +0.141925 pp | 0/0/0 |
| NVDA | +8.295863 pp | CA: +8.295863 pp | CA: +8.295863 pp | 0/0/0 |

## 04. Operating-margin change, agents — L3

**Request:** Calculate FY2024-to-FY2025 operating-margin change.
**Input:** mode=agents; formula=operating_margin_change; periods=FY2025, FY2024.
**Purpose:** Review both components and their source applicability; preserve Python arithmetic.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.460577 pp | CA: +0.460577 pp | CA: +0.460577 pp | 0/2/0 |
| TSLA | -2.650747 pp | ERR | CA: -2.650747 pp | 0/2/0 |
| MSFT | +0.977657 pp | ERR | CA: +0.977657 pp | 0/2/0 |
| AMZN | +0.403352 pp | UA | CA: +0.403352 pp | 0/2/0 |
| WMT | +0.141925 pp | ERR | CA: +0.141925 pp | 0/2/0 |
| NVDA | +8.295863 pp | CA: +8.295863 pp | CA: +8.295863 pp | 0/2/0 |

## 05. Final-ratio change, deterministic — L2

**Request:** Calculate FY2024-to-FY2025 current-ratio change.
**Input:** mode=deterministic; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Four inputs; annual balance instants and consolidated scope matter.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/0/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/0/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/0/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/0/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/0/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/0/0 |

## 06. Final-ratio change, agents — L3

**Request:** Calculate FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Two mandatory component reviews in Final; scope mistakes cannot authorize calculation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

Tesla Main finishes correctly after rejecting a model-approved VIE subset and recovering; its six calls are a blocked near miss. Final makes two Verifier calls after earlier eligibility filtering. This is different from item 10’s deliberately promoted Total assets fault.

## 07. Natural-language planning — L3

**Request:** How did the current ratio change from FY2024 to FY2025?
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Planner maps the actual question to a registered task; Final then reviews both components.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 1/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 1/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 1/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 1/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 1/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 1/2/0 |

## 08. Missing years, deterministic — L2

**Request:** Attempt current-ratio change from FY2009 to FY2010.
**Input:** mode=deterministic; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correctly stop for unsupported periods in the supplied filing.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 09. Missing years, agents — L2

**Request:** Attempt current-ratio change from FY2009 to FY2010.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Agent mode must not invent inputs; no candidate means no Verifier call.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 10. Deliberately wrong candidate and recovery — L4

**Request:** Calculate current-ratio change, but promote Total assets as the current-assets candidate.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Fault injection retains valid evidence. Final must reject the wrong candidate, use Corrector, then reverify the replacement.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | UA | CA: +0.025980 ratio units | 0/3/1 |
| TSLA | +0.139494 ratio units | UA | CA: +0.139494 ratio units | 0/3/1 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/3/1 |
| AMZN | -0.012919 ratio units | UA | CA: -0.012919 ratio units | 0/3/1 |
| WMT | -0.009184 ratio units | UA | CA: -0.009184 ratio units | 0/3/1 |
| NVDA | +0.268560 ratio units | UA | CA: +0.268560 ratio units | 0/3/1 |

Main fails all six controls: five recovery refusals, one earlier Microsoft parser exception. Final uses six model-led replacements, one Corrector call per company; all return through mandatory review.

## 11. Final-ratio repeat #1 — L3-R

**Request:** Repeat FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

## 12. Final-ratio repeat #2 — L3-R

**Request:** Repeat FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

## 13. Final-ratio repeat #3 — L3-R

**Request:** Repeat FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

## 14. Final-ratio repeat #4 — L3-R

**Request:** Repeat FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

## 15. Final-ratio repeat #5 — L3-R

**Request:** Repeat FY2024-to-FY2025 current-ratio change.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2025, FY2024.
**Purpose:** Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | +0.025980 ratio units | CA: +0.025980 ratio units | CA: +0.025980 ratio units | 0/2/0 |
| TSLA | +0.139494 ratio units | CA: +0.139494 ratio units | CA: +0.139494 ratio units | 0/2/0 |
| MSFT | +0.078492 ratio units | ERR | CA: +0.078492 ratio units | 0/2/0 |
| AMZN | -0.012919 ratio units | CA: -0.012919 ratio units | CA: -0.012919 ratio units | 0/2/0 |
| WMT | -0.009184 ratio units | CA: -0.009184 ratio units | CA: -0.009184 ratio units | 0/2/0 |
| NVDA | +0.268560 ratio units | CA: +0.268560 ratio units | CA: +0.268560 ratio units | 0/2/0 |

## 16. Missing-year repeat #1 — L2-R

**Request:** Repeat the unsupported FY2009-to-FY2010 request.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correct abstention should remain stable; no invented candidate or unnecessary generation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 17. Missing-year repeat #2 — L2-R

**Request:** Repeat the unsupported FY2009-to-FY2010 request.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correct abstention should remain stable; no invented candidate or unnecessary generation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 18. Missing-year repeat #3 — L2-R

**Request:** Repeat the unsupported FY2009-to-FY2010 request.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correct abstention should remain stable; no invented candidate or unnecessary generation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 19. Missing-year repeat #4 — L2-R

**Request:** Repeat the unsupported FY2009-to-FY2010 request.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correct abstention should remain stable; no invented candidate or unnecessary generation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## 20. Missing-year repeat #5 — L2-R

**Request:** Repeat the unsupported FY2009-to-FY2010 request.
**Input:** mode=agents; formula=current_ratio_change; periods=FY2010, FY2009.
**Purpose:** Correct abstention should remain stable; no invented candidate or unnecessary generation.

| Company | Expected | Main | Final | Final P/V/C |
|---|---|---|---|---|
| AAPL | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| TSLA | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| MSFT | Abstain: unsupported years | ERR | CAB | 0/0/0 |
| AMZN | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| WMT | Abstain: unsupported years | CAB | CAB | 0/0/0 |
| NVDA | Abstain: unsupported years | CAB | CAB | 0/0/0 |

Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.

## Interpreting the differences

- Main has 24 operational errors: twenty Microsoft parser errors and four citation-contract errors across Tesla and Walmart.
- Main also has eleven unexpected abstentions. The exact per-case grade/reason and historical timings are retained in MAIN_VS_FINAL_CASES.csv.
- Final has 78 correct answers and 42 correct abstentions, raising correct closures from 85/120 in Main to 120/120.
- Each ratio repeat still uses two Final Verifier calls. Each missing-year repeat uses zero generation calls. A repeated request does not create independent accounting facts.
- Every Final controlled recovery uses three Verifier calls (wrong assets, replacement assets, liabilities) and one Corrector call.
- The separate historical Walmart Net sales challenge is outside these twenty requests and is not newly rerun under Final.

## Source files

[Frozen request/reference definitions](../../artifacts/comparison-2026-12-07/cases-120.json) · [Final case records](../../artifacts/mandatory-agent-review-2026-12-08/artifacts/full-evaluation-120/cases) · [Main/Final CSV](MAIN_VS_FINAL_CASES.csv) · [Approved summary](PRESENTATION_DATA.json)
