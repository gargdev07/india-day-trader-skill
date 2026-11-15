# Strategy research gaps

From `research/master_report.py`. Nothing here is fixed by changing a verdict.

* **breakout_20d@1**: look-ahead audit flagged {'price scale': 49} (E00274)
* **bull_flag@1**: look-ahead audit flagged {'price scale': 54} (E00276)
* **gap_and_go@1**: not testable: no 5-minute history for the development period
* **intraday_mean_reversion@1**: not testable: no 5-minute history for the development period
* **opt_bull_put_spread@1**: revision E00299 passes validation after the rejection; the status stays REJECTED
* **oversold@1**: look-ahead audit flagged {'price scale': 56} (E00307)
* **oversold_bounce@1**: look-ahead audit flagged {'price scale': 53} (E00310)
* **reclaim_ma20@1**: look-ahead audit flagged {'price scale': 57} (E00313)
* **vwap_reclaim@1**: not testable: no 5-minute history for the development period
