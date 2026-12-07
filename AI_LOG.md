# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-12-04 | Sal Talwar | AI chat assistant | A team build guide for Group 3's Brightspace question, with the complete source of the tracker (`tracker.py`, `app.py`, two test files, `pytest.ini`, `requirements.txt`) and the formulas for an Excel benchmark | Kept the six files as written, in their own `group3_tracker/` folder so the instructor's starter app stays untouched. Scope: equal quantities, two \$1 binary contracts, fills at the stated asks, fixed fees per order, illustrative inputs | An AI check of the guide rebuilt the six files, ran the 15 tests and walked the four demo clicks; it flagged the slide 9 → 8 citation, Windows-only commands and the `.venv` folder. Sal ran the app before committing it (`8f0bff9`) |
| 2026-12-05 | Dylan Kim | Claude | Commit the Excel benchmark that the AI generated from the guide's formulas (`verification.xlsx`) | Kept the workbook. On 2026-12-07 its citation was corrected to slide 8 and a fee-rule check was added | Sal confirmed the commit reached GitHub (`c6e4ff3`). On 2026-12-07 the workbook was recalculated in LibreOffice: \$99.50, \$101.07, −\$1.07 and 85.93¢ match deck slide 8 and the app |
| 2026-12-07 | Bright Li | Claude (Claude Opus 5.5, claude.ai) | Review the repository against `RUBRIC.md`, list what is still missing, check the live app, and run both test suites on the app's pinned versions | Kept the gap list: README and AI log still templates, no critic or examiner run, CI not running the tracker tests, slide 9 citation, no demo backup, and Bright's own earlier commits only placeholder text | Read `RUBRIC.md` and every file at `1db5f0d`; 15 tracker tests and 4 starter tests passed (Python 3.12.3, streamlit 1.68.0, pytest 9.2.0); recomputed the slide-8 numbers with exact fractions in a separate script; clicked the four demo steps on the live app (screenshots in `group3_tracker/screenshots/`) |
| 2026-12-07 | Bright Li | Claude Opus 5.5, fresh read-only session | Critic review of `1db5f0d`, following `.github/agents/critic.agent.md` | All nine findings logged in section 2 | Reproduced the high-severity finding in Streamlit's AppTest before acting on it (1,000 contracts showed +\$3.43 and the green message) and recomputed the deck's fee rule by hand |
| 2026-12-07 | Bright Li | Claude Opus 5.5 | Fix the verified critic findings: the deck's fee rule as the default, a break-even that recomputes fees, source and labels on screen, a source comment on every test, more tests, a CI job for the tracker, a fee check in the workbook | Kept the guide's typed-in fees as an option and the defaults unchanged (−\$1.07). Kept 0¢ and 100¢ as limiting cases (partial disagreement with finding 8). Changes went through pull request #1 | 43 tests pass (15 before), with fee values from deck slides 7, 8, 9 and 11; eight wrong display lines that used to pass the suite now fail it; the updated app was run in a local browser before merging; the workbook gives the same 85.88¢ |
| 2026-12-07 | Bright Li | Claude Opus 5.5, fresh read-only session | Examiner practice on `1db5f0d`, following `.github/agents/examiner.agent.md`. The team was not present, so no answers were collected | Its report and six practice questions are in section 3; its fix list became our to-do list | Compared each gap it named with the repository; criterion 6 left "not assessed" |
| 2026-12-07 | Bright Li | Claude Opus 5.5 | Draft the README, `PLAN.md`, the App line in `AGENTS.md` and this log from the code, the deck and the two reviews | Edited for accuracy: every number traced to the deck, the tests or the workbook; links to Kalshi's fee pages; textbook sections checked against the publisher's table of contents for Hull's 11th edition | Checked each README number against the test suite and the live app |
| 2026-12-07 | Bright Li | Claude Opus 5.5 | Merge pull request #1 (squash, `a53076e`), check the live app, retake the screenshots | The live app showed an ImportError after the merge: Streamlit Community Cloud kept the old `tracker` module in memory. Reproduced it with a long-running local server and fixed it by reloading the module (`0ff0880`) | Live app checked again after each push; five screenshots retaken at `0ae1c14` |
| 2026-12-07 | Bright Li | Claude Opus 5.5, fresh read-only sessions | Critic review 2 and examiner run 2 on `a05b63c` (the pull request head, same files as `a53076e`) | Review 2 findings and responses in section 2; examiner report in section 3 | Reproduced each critic finding (AppTest, LibreOffice) before fixing it; ten mutations it found unguarded now fail the tests |
| 2026-12-07 | Bright Li | Claude Opus 5.5 | Fix review 2: entered-fee warning, sidebar rounding, break-even notes, per-leg and unequal-rate tests, workbook fees, README claims | Kept the typed-fee mode (with a warning) rather than removing it | 51 tests pass. `03b117c` failed CI because the app commit it tests had not gone through yet; `0ae1c14` fixed it three minutes later, and `main` is green |
| 2026-12-07 | Bright Li | n/a | Correction to the 2026-12-05 row: 85.93¢ is worked out from slide 8's numbers (it is not printed on the slide) and is the break-even with fees held fixed; with fees recomputed the app shows 85.88¢ | Row above kept unchanged, as AGENTS.md asks | n/a |

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

**Review 1:** 2026-12-07, commit `1db5f0d` (the version deployed on December 5-6). The critic ran 15
tracker tests (all passed) and found that CI collected only the 4 starter tests.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-07 | 1db5f0d | 1. Fees are typed-in amounts fixed at the slide-8 values. At 1,000 contracts the page showed "Lowest net outcome \$3.43" and the green "survives fees" message, but the deck's own rule gives fees of \$7.66 + \$7.92 and a net of −\$10.58; at 50¢/48¢ it showed +\$0.43 for a −\$1.50 trade | high | Verified in AppTest and by hand. Fees now follow the deck's rule, rate × contracts × P × (1 − P) rounded up to the cent, with a rate per leg (Kalshi 7%, Polymarket 4%); typed-in fees remain an option (`app.py`, `tracker.py`, pull request #1) | `test_fee_rule_matches_deck`, `test_four_leg_example_slide_9`, `test_rule_fees_scale_with_quantity`, `test_screen.py::test_fees_follow_quantity` |
| 2026-12-07 | 1db5f0d | 2. The README, AI log and PLAN were still the template; "How to run" ran the starter app; Bright's commits only added greetings, which do not count for criterion 7 | high | Agreed. README, `PLAN.md`, the `AGENTS.md` App line and this log written. Bright's own-account commits now add the CI job, the screenshots, the fixes and the documentation | n/a (documentation) |
| 2026-12-07 | 1db5f0d | 3. The defaults are labelled asks, but slide 8 says they are displayed snapshot prices ("real buy prices are a bit higher"); "the spread is already reflected in the asks" is false for the defaults | med | Agreed. A caption under the title names the source and date and says these are displayed prices used as if they were asks; the method text now says so; the README Data table marks each default as observed, derived or computed. We did not add a spread input: the user can type real asks | `test_demo_in_streamlit` reads every default number |
| 2026-12-07 | 1db5f0d | 4. The 85.93¢ break-even holds the NO fee at \$0.80; under the rule the NO fee at 85.93¢ is \$0.85, so the pair loses \$0.05 and the break-even is 85.88¢; four decimals overstate precision | med | Agreed. The app searches a 0.01¢ grid with fees recomputed (85.88¢), shows the fixed-fee 85.93¢ for comparison, and uses two decimals | `test_rule_break_even_no_ask`, `test_rule_break_even_definition` |
| 2026-12-07 | 1db5f0d | 5. Tests do not name their sources and never check the fee rule; six wrong display lines still passed all 15 tests; the workbook repeats the app's formulas | med | Agreed. Source comment above every test; fee rule checked against deck slides 7, 8, 9 and 11; screen tests read every default number; cash flows rechecked with exact fractions; workbook gets a fee-rule check and a break-even table. We partly disagree on the workbook: it is a separate implementation in a different tool, and the README now says it catches coding mistakes, not a wrong model | 28 new tests; the six display mutations (and two more) now fail the suite |
| 2026-12-07 | 1db5f0d | 6. GitHub Actions ran only the 4 starter tests | med | Fixed: a second job runs `pytest` in `group3_tracker/` on Python 3.12 with the pinned requirements (commit [a50cf33](https://github.com/dkim09villanova/predictions-markets-app/commit/a50cf332fdb0044d027c660557f85d0c7c02b68a)) | CI now runs all 43 tracker tests |
| 2026-12-07 | 1db5f0d | 7. The example's source, date and event were missing from the page and the repository | med | Fixed: caption on the page and the README Data table (Kalshi "Fed hikes on Oct 28", DeFi Rate snapshot, Oct 21, 2026, slide 8). No data file added: the two prices are quoted from our own deck and the inputs are typed | n/a |
| 2026-12-07 | 1db5f0d | 8. Asks of 0¢ and 100¢ are accepted; a fee typed as 0.765 shows as 0.77 but was used as 0.765 | low | Partly fixed: typed values are now used exactly as displayed (two decimals). We kept 0¢ and 100¢ as limiting cases that the tests use; the page and README say real venues quote 1¢ to 99¢ | `test_entered_fees_stay_fixed` (0.765 is used as 0.77) |
| 2026-12-07 | 1db5f0d | 9. "Venues may decide differently" does not fit a same-venue example | low | Agreed: renamed "Contracts may resolve differently". The per-leg fee rate covers a cross-venue pair (Kalshi 7%, Polymarket 4%) | `test_demo_in_streamlit` uses the new label |

What the critic checked and found no problem with: cents-to-dollar conversion, signs, the slide-8
numbers (recomputed independently), the four mismatch rows, the \$0.50 fee budget, the fixed-fee
85.93¢ algebra, Decimal handling of inputs, rejection of invalid inputs, the +/− buttons, LaTeX-safe
text, pinned versions, and no secrets or licensed data.

**Review 2:** 2026-12-07, commit `a05b63c` (head of pull request #1; merged unchanged as `a53076e`). The
critic ran 43 tracker tests (all passed), recomputed the app's numbers independently and found them
correct; its findings concern what surrounds them.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-07 | a05b63c | 1. The backup screenshots showed the old app, including 85.93¢ breaking even | high | Agreed. Retaken on the live app at `0ae1c14` (five images, 03 and 04 renamed, 05 added for 1,000 contracts); README says which commit they show | n/a |
| 2026-12-07 | a05b63c | 2. Entered-fee mode brings back the false profit (1,000 contracts: +\$3.43) with no warning and says "entered by you" | med | Agreed. The page now warns with the 7% rule's fees when entered fees differ (\$7.66 + \$7.92 here) and says "entered". We kept the mode for other fee schedules | `test_entered_fees_warn_when_they_differ_from_the_rule` |
| 2026-12-07 | a05b63c | 3. No test used unequal rates or checked which leg pays; eight mutations (swapped rates, swapped legs) passed all 43 tests | med | Agreed. Added slide 11 with 7% and 4% in code and on screen, a 38.35¢ break-even, per-leg payouts and table columns; corrected two README claims | `test_unequal_fee_rates_slide_11` (two), `test_rule_break_even_unequal_rates`, `test_each_leg_pays_by_its_own_contract`; ten mutations now fail |
| 2026-12-07 | a05b63c | 4. The workbook's main block kept typed fees, so at 1,000 contracts it showed +\$3.43 beside −\$10.58 | med | Agreed. B5 and B6 now take the rule's fees (B30, B31) and can be typed over; labels updated. At 1,000 contracts the sheet now shows −\$10.58 throughout | Recalculated in LibreOffice at 100 and 1,000 contracts |
| 2026-12-07 | a05b63c | 5. `shown()` rounded the typed text, not the value the sidebar displays (85.895 showed 85.89 but was used as 85.90) | low | Agreed. It now rounds the exact stored value half-up, as the browser does | `test_rounding_matches_the_sidebar` |
| 2026-12-07 | a05b63c | 6. The break-even note said "The two differ" when both numbers were equal, and its reason could be wrong | low | Agreed. It now says when both give the same answer and otherwise states the two NO fees | `test_break_even_notes` |
| 2026-12-07 | a05b63c | 7. Break-even wording claimed too much for small orders and at 100¢ | low | Agreed. "One step higher" is dropped at 100¢; a note explains small orders; README wording fixed | `test_small_order_break_even`, `test_break_even_notes` |
| 2026-12-07 | a05b63c | 8. Some cited sources did not match (slide 9 profits, rows 36–41 for 85.93¢, the 85.93¢ row in this log) | low | Agreed. README rows reworded; a dated correction row added in section 1 | n/a |

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

### Run 1: 2026-12-07, commit `1db5f0d` (before the fixes)
- Date and commit reviewed: 2026-12-07, `1db5f0d` ("Update live app link", 2026-12-05).
- Team members (3), GitHub usernames, and own-account commit links: Dylan Kim, dkim09villanova,
  [c6e4ff3](https://github.com/dkim09villanova/predictions-markets-app/commit/c6e4ff359121aed0b148441235c80db45e43c2d6);
  Sal Talwar, stalwar5399,
  [8f0bff9](https://github.com/dkim09villanova/predictions-markets-app/commit/8f0bff92800292dbaffece9f096ff68b312b1b8d);
  Bright Li, lightyearahead (laptop commits linked to his second account, 1ightyears): none
  verified at this commit.
- Evidence inspected and evidence it could not see: it read the repository files, the commit
  history with each author's GitHub account, the team's pytest output (15 and 4 passed) and the four
  live-app screenshots. It could not run code, open the live app or GitHub, read the workbook, or see
  commit diffs. The team was not present, so no answers were collected and none were simulated.

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | 3 | 25 | 21.25 | Bounded question and a fitting method; its hand arithmetic matched (\$101.07, −\$1.07, 85.93¢, +\$98.93/−\$101.07). Gaps: README placeholders; fixed fees can flip the conclusion (1,000 contracts showed the green message); "NO on B · implied chance" did not say what it is the chance of. Next: write the question, method and limitations, including how fees change with quantity and price |
| 2. Verification | 3 | 25 | 21.25 | 15 tests with hand-checkable expected values, edge cases and an AppTest run. Gaps: no source comments, workbook undocumented, no statement of tolerances or limits, CI ran only the starter tests. Next: source comments and a README Tests section |
| 3. Working app | 3 | 10 | 8.5 | Four demo states in the screenshots; units shown; invalid input stopped with an error. Gaps: "How to run" ran the starter app; screenshots not in the repository. Next: fix "How to run" and commit the screenshots |
| 4. Data and privacy | 2 | 10 | 6.5 | No data files or credentials; inputs labelled illustrative. Gaps: no source or date for the quotes and fees; nothing on what was shared with AI tools. Next: fill the README Data section |
| 5. Agent supervision | 0 | 10 | 0 | `AI_LOG.md` was the unchanged template: no AI use disclosed, no critic review recorded. Next: record AI use and a fresh critic review |
| 6. Group presentation and demo (practice) | not assessed | 15 | not assessed | No live questions or demo yet. Next: practise the six questions below, each member leading at least one |

Team subtotal: 57.5 of the 80 points assessed (criterion 6 not assessed, so no total out of 95).

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| Dylan Kim | dkim09villanova | [c6e4ff3](https://github.com/dkim09villanova/predictions-markets-app/commit/c6e4ff359121aed0b148441235c80db45e43c2d6) | 5 |
| Sal Talwar | stalwar5399 | [8f0bff9](https://github.com/dkim09villanova/predictions-markets-app/commit/8f0bff92800292dbaffece9f096ff68b312b1b8d) | 5 |
| Bright Li | lightyearahead | none at this commit (only greetings under 1ightyears) | not assessed |

Practice questions for December 8 (each member leads at least one; record a one-line summary of
each answer after practice):
1. In two sentences, what decision does the tracker help a user make? With the defaults, what
   should the user conclude, and which numbers on screen support that?
2. Work out "Total paid" (\$101.07) and "Lowest net outcome" (−\$1.07) from the sidebar inputs.
   What unit is each input in, and where does the code turn cents into dollars?
3. How do you know \$101.07 and the break-even NO ask are right without trusting `tracker.py`?
   Where do the tests' expected values come from, what does `verification.xlsx` recompute, and what
   can the passing tests not establish?
4. Switch to contracts that may resolve differently and explain the −\$101.07 and +\$98.93 rows.
   Then set 1,000 contracts: why does the result change, and should a user believe it?
5. What does the 87.00% "implied chance" for NO on B mean, and why is it not a forecast? What is
   the most important thing the app cannot tell a user before trading this pair?
6. Why Decimal arithmetic, why the fee rule, and why show settlement mismatches without a
   probability? Which of these came from an AI tool, and how did you check it?

Examiner fix list and what we did:
1. AI log (criterion 5): sections 1 and 2 written and the first critic review logged; this report
   pasted here.
2. Bright's criterion 7: own-account commits as lightyearahead (CI job
   [a50cf33](https://github.com/dkim09villanova/predictions-markets-app/commit/a50cf332fdb0044d027c660557f85d0c7c02b68a),
   screenshots [1833251](https://github.com/dkim09villanova/predictions-markets-app/commit/18332514b2187049767eed042931698a3640f3d6),
   pull request #1, documentation).
3. README: every placeholder replaced; template note and stray line removed; "How to run" points to
   `group3_tracker/`; App line filled in `AGENTS.md`.
4. Fees and labels: the fee rule is now the default (critic finding 1); "NO on B · implied chance"
   is explained in the README; the fee source and date are cited.
5. Tests and CI: source comments, README Tests section, CI job for the tracker tests.
6. Demo day: open the live app shortly before class; screenshots are the backup.

### Run 2: 2026-12-07, commit `a05b63c` (pull request #1 head, merged unchanged as `a53076e`)
- Team members and own-account commits: Dylan Kim, dkim09villanova,
  [c6e4ff3](https://github.com/dkim09villanova/predictions-markets-app/commit/c6e4ff359121aed0b148441235c80db45e43c2d6);
  Sal Talwar, stalwar5399,
  [8f0bff9](https://github.com/dkim09villanova/predictions-markets-app/commit/8f0bff92800292dbaffece9f096ff68b312b1b8d);
  Bright Li, lightyearahead,
  [a50cf33](https://github.com/dkim09villanova/predictions-markets-app/commit/a50cf332fdb0044d027c660557f85d0c7c02b68a).
- Evidence: every text file at `a05b63c`, the team's pytest output (43 and 4 passed) and commit
  history. It could not run code, open the live app, GitHub, the workbook or the deck. The team was not
  present; no answers were simulated.

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | 4 | 25 | 25 | Bounded question, fitting method; its hand arithmetic matched every displayed number. Next: explain the implied-chance figures on screen (done in `0ae1c14`) |
| 2. Verification | 4 | 25 | 25 | Sourced tests, boundaries, invalid inputs, CI. Gaps: per-leg columns untested; "every number" overstated. Next: both done (critic review 2) |
| 3. Working app | 3 | 10 | 8.5 | Works in AppTest; units and labels clear. Gap: live app not yet updated and screenshots stale. Next: merge, check, retake (done) |
| 4. Data and privacy | 3 | 10 | 8.5 | Sources, dates and transformations documented. Gap: Polymarket 4% had no published source. Next: linked Polymarket's current fee page and labelled 4% as the deck's figure (done) |
| 5. Agent supervision | 3 | 10 | 8.5 | AI use, critic review 1 and examiner run 1 logged with responses. Gaps: tool not named for the 2026-12-04 guide; critic review of the final version. Next: critic review 2 logged above; Sal to confirm the tool |
| 6. Group presentation and demo (practice) | not assessed | 15 | not assessed | No answers yet. Next: rehearse the questions, each member leading at least one |

Team subtotal: 75.5 of the 80 points assessed (run 1: 57.5). Criterion 7: 5 for each student.

New practice questions (answer summaries to be added after rehearsal):
1. The coverage line says some leg always pays, yet the lowest net outcome is −\$1.07. How are both true?
2. Work out the NO fee (\$0.80) and total paid (\$101.07) aloud. Which way does the NO fee move as the NO ask falls toward 50¢?
3. Show without the code why 85.88¢ breaks even and 85.89¢ loses, and why 85.93¢ differs.
4. At one contract the loss is −\$0.015. Why three decimals? What happens with an invalid quantity or ask?
5. Pick two limitations; which way does each move the real result, and could either flip the verdict?
6. Why the fee rule by default, why keep typed fees and 0¢/100¢, and what did you check yourselves?
