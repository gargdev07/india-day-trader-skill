# Paper continuity repair  -  19 December 2026

- The observer, automatic planner and release evidence now detect missing primary NSE cash sessions from the original capture. Special market sessions count; weekends or holidays are excluded only when verified by the calendar.
- Replacement captures cannot jump over missing opening and closing accounting. The observer also refuses to guess the preceding cash session when the preceding calendar is unverified.
- The release report includes accounted and missing sessions separately from qualifying observations. Incomplete quotes or marks do not qualify.
- A new test reproduces a missing intervening session. A legacy supervisor test fixture now supplies its clock explicitly, as does the actual supervisor constructor.
- The 29 focused target-book, target-shadow, coordinator and release tests passed after changes. The broad regression set is being checked separately; the full suite was stopped after its initial legacy-fixture failure was identified and corrected, so no fresh full-suite pass is claimed.
- The current read-only readiness check confirmed validated/adjusted cash data through 17 December, required 18 December, no verified next monthly session, zero qualifying observed sessions, no passing execution-path holdout and no live route. The Saturday coordinator correctly took no action.
- Reused the already reconciled monthly ETF control for comparison: 18.94% base return, 18.23% stressed, versus 12.00%, 4.46%, 8.69% for the three momentum development accounts. The ETF control is not a fully exposure-matched out-of-sample comparison. No strategy was promoted and no order was sent.

Final verification: the targeted supervisor regression also passed (1 test), and all three candidate readiness checks were rerun. The wider regression run was interrupted after 52 test progress marks without a completion summary; it is not certified as a pass.
