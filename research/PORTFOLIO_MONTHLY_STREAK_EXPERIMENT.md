# Monthly portfolio loss accounting

Exploratory experiment, 17 December 2026. Earlier development results have already been viewed.

The previous replay suspended a monthly diversified strategy after four individual losing stock exits. Test whether counting negative completed calendar months better represents the portfolio decision horizon. Retain the four-period strategy threshold, the six-period account threshold, daily loss limits, drawdown limits, position caps and public-event guard profile 2. A period now means a completed calendar month for the streak checks in this dedicated research account.

Evaluate plain, high52 and lowvol on the existing development window only. Record all three trials and compare to the same price-only benchmark. Do not promote a candidate on this result alone. A separate validation protocol is required before any holdout or paper deployment.

Run `python research/run_public_event_guards.py --root ../qdata --profile 2 --monthly-streak`.
