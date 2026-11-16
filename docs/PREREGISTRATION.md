# Pre-specified analysis plan (written before the Phase 2 regressions were run)

**Primary hypothesis (H1):** After a supplier's earnings announcement, its customer's Fama-French-3 abnormal return over
trading days +1 to +5 is associated with the supplier's announcement-day abnormal return (standardized by its
estimation-window residual sd). H0: slope = 0.

**Primary specification:** pooled OLS, `customer CAR[1,5] ~ supplier shock_z`, FF3 abnormal returns (estimation window
[-250,-30], >=120 obs), events only after the pair's first public 10-K disclosure date, events where the customer's own
earnings reaction falls in [0,+5] excluded, standard errors clustered by calendar date, plus a date-cluster bootstrap CI.

**Secondary family (8 tests, Holm-corrected together):** {supplier->customer, customer->supplier} x {day 0, day +1, [1,5], [1,10]}.

**Everything else is exploratory** and labeled as such: FF3+SMH controls, raw (unstandardized) shocks, winsorizing,
semiconductor vs non-semiconductor split, large-shock subsample.

**Placebos:** (a) random non-event days for the same pairs; (b) real event days with the customer replaced by a random
unlinked firm. **No specification will be added after seeing results.**
