from india_quant.research.intraday_relative_strength import signal


def bars(end):
    return [{'o':100.,'c':100.,'h':100.,'l':100.} for _ in range(5)]+[{'o':100.,'c':end,'h':max(100.,end),'l':min(100.,end)}]


def test_relative_strength_fixed_rule_uses_only_six_complete_bars():
    assert signal(bars(102),bars(101)) is True
    assert signal(bars(101),bars(102)) is False
    assert signal(bars(99),bars(98)) is False
    assert signal(bars(102)+[None],bars(101)+[None]) is True
    assert signal(bars(102)[:5],bars(101)) is None


def test_invalid_morning_bar_is_unresolved_not_exception():
    from india_quant.research.afternoon_direction import valid_bar
    invalid = bars(102)
    invalid[2]['o'] = None
    assert not valid_bar(invalid[2])
    assert signal(invalid, bars(101)) is None
    assert not valid_bar({'o': 100., 'h': 100., 'l': 100., 'c': 100.}, volume=True)
    assert not valid_bar({'o': 100., 'h': float('inf'), 'l': 100., 'c': 100.})
