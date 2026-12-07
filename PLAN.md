# PLAN.md

The team's working plan. Agents read and update this file, so a new session can pick up where
the last one stopped. Keep it short; replace old content instead of adding to it.

## Current goal
Be ready for the December 8 demo: the fixed app deployed, README and AI_LOG complete (critic and
examiner logged), backup screenshots current, and every member able to present one part.

## Decisions so far
- 2026-12-04: Build the tracker in its own folder, `group3_tracker/`, so the instructor's starter
  app and tests stay unchanged.
- 2026-12-04: Scope: two \$1 binary contracts, YES on A and NO on B, equal quantities, both orders
  filled at the stated asks, binary settlement, no interest. Inputs are illustrative (deck slide 8,
  DeFi Rate snapshot of Oct 21, 2026).
- 2026-12-04: Units: asks in cents per contract, fees in USD per whole order, results in USD.
  `Decimal` arithmetic so cent amounts are exact; tests compare exact values.
- 2026-12-05: Independent references: deck slide 8 and `group3_tracker/verification.xlsx`.
- 2026-12-06: Deployed on Streamlit Community Cloud from `main`, entry point
  `group3_tracker/app.py`, Python 3.12 (the first build defaulted to 3.14 and was redone).
- 2026-12-07: Fees follow the deck's rule by default, rate × contracts × P × (1 − P) rounded up to
  the cent, because fixed fees showed a false profit at other sizes (critic finding 1). Typed-in
  fees stay available for other fee schedules. Defaults still give \$0.77 + \$0.80.
- 2026-12-07: Break-even NO ask recomputes both fees at each price on a 0.01¢ grid (85.88¢); the
  fixed-fee figure (85.93¢) is shown for comparison.
- 2026-12-07: Keep 0¢ and 100¢ as allowed limiting cases (critic finding 8, partly disagreed).
- 2026-12-07: GitHub Actions runs the tracker tests from `group3_tracker/` as well as the starter
  tests.

## Next steps
1. Each member reads the README and AI_LOG and rehearses one demo step (README section "Demo: four
   steps on the live app"; screenshots in `group3_tracker/screenshots/`).
2. Before class on December 8: open the live link on a second device and check the four steps.
3. Practise the examiner's six questions as a team and record a one-line answer summary for each in
   `AI_LOG.md` section 3.

## Open questions
- Is one deployment from Dylan's Streamlit account enough, or does the instructor want the link
  to open for each member? (It is public, so it should.)
