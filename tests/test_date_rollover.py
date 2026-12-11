"""Board estimates with a wrong date around midnight are corrected (or dropped if implausible)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analysis"))
from data import _fix_date_rollover  # noqa: E402


def test_rollover_fixed_and_garbage_dropped():
    s = pd.to_datetime(["2026-12-11 01:00", "2026-12-11 01:00", "2026-12-10 23:50", "2026-12-11 01:00"], utc=True)
    e = pd.to_datetime(["2026-12-10 01:06", "2026-12-11 01:21", "2026-12-11 00:10", "2026-12-14 09:00"], utc=True)
    out = _fix_date_rollover(pd.Series(s), pd.Series(e))
    d = (out - pd.Series(s)).dt.total_seconds() / 60
    assert d.iloc[0] == 6          # previous-day date corrected to +6 min
    assert d.iloc[1] == 21         # normal value untouched
    assert d.iloc[2] == 20         # crossing midnight is normal, untouched
    assert pd.isna(out.iloc[3])    # 3 days off: not a rollover, dropped
