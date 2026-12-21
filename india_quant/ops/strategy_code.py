"""Read-only, exact current implementation for a registered strategy or fixed runtime candidate."""
import hashlib
import inspect
from dataclasses import asdict
from pathlib import Path

from ..strategy import registry
from . import REPO

def _source(obj):
    path = Path(inspect.getsourcefile(obj)).resolve()
    root = Path(REPO).resolve()
    relative = path.relative_to(root)
    if relative.parts[0] != "india_quant":
        raise ValueError("not project implementation")
    lines, start = inspect.getsourcelines(obj)
    code = "".join(lines)
    return {"name": obj.__name__, "path": relative.as_posix(), "line": start,
            "source": code, "sha256": hashlib.sha256(code.encode()).hexdigest()}

def describe(key):
    if key in registry.REGISTRY:
        cls = registry.REGISTRY[key]
        d = cls.DEFINITION
        blocks, generated = [], []
        for c in cls.__mro__:
            if not c.__module__.startswith("india_quant.strategy.") or c.__name__ == "Strategy":
                continue
            try:
                blocks.append(_source(c))
            except OSError:
                # The library constructs some version classes with type().
                # Their actual executable rules are inherited; show the variant
                # attributes rather than inventing source for a generated class.
                if any(inspect.isfunction(v) for v in vars(c).values()):
                    raise
                generated.append({"class":c.__name__, "setup":getattr(c,"SETUP",None),
                                  "inherits":c.__base__.__name__})
        from ..strategy import library
        if getattr(cls,"SETUP",None):
            blocks.append(_source(library.find_setups))
        if not blocks:
            raise ValueError("strategy implementation unavailable")
        return {"key": key, "definition": asdict(d), "fingerprint": d.fingerprint(),
                "blocks": blocks, "generated": generated, "scope": "Current local strategy class and inherited rule classes. Shared indicator, fill, sizing and execution helpers apply separately; historical experiment fingerprints and engine versions are shown in evidence."}
    from ..intraday import strategies as I
    from ..intraday.runtime import load_intraday_config
    from .registry import INTRADAY_CANDIDATES
    sid, sep, version = key.partition("@")
    if not sep or version != "runtime" or sid not in INTRADAY_CANDIDATES:
        raise ValueError("unknown strategy key")
    config = next(x for x in load_intraday_config()["strategies"] if x["id"] == sid)
    cls = I.TYPES[sid]
    blocks = [_source(c) for c in cls.__mro__ if c.__module__ == I.__name__]
    rule = I.CANDIDATE_RULES.get(sid)
    if rule:
        blocks.insert(0, _source(rule))
    blocks.extend(_source(x) for x in (I.capped_qty, I.square_off, I._time_exit_spec, I._today, I._hm) if x)
    if rule:
        blocks.append(_source(I._exit_spec))
    text = {"intraday_orb": (
        "First completed candle closing above the opening range high, with the range beginning at 09:15; no second breakout, no entry if already held.",
        "Stop at opening range low; timed session exit. No profit target is attached by this probe."),
        "intraday_orb_volume": (
        "First close above the opening range high, valid range width, volume confirmation, entry cutoff and quality checks.",
        "Opening range low or midpoint stop; target at configured R multiple; timed session exit."),
        "intraday_vwap_reclaim": (
        "Candle closes above its open and session VWAP after a recent qualifying deviation below VWAP; prior candle not already above VWAP; risk and time filters.",
        "Lowest low of qualifying lookback stop; target at configured R multiple; timed session exit.")}[sid]
    definition = {"hypothesis": config.get("note"), "entry": text[0], "exit": text[1],
                  "stop": text[1], "params": config.get("params", {}), "timeframe": config["timeframe"],
                  "time_rules": "Completed candles only; engine session square-off.",
                  "sizing": "Risk-based whole-share sizing, subject to sleeve and order caps.",
                  "risks": "Unregistered runtime candidate; not eligible for real orders.",
                  "source": "config/intraday/intraday.json", "enabled": bool(config.get("enabled"))}
    return {"key":key, "definition":definition, "fingerprint":None, "blocks":blocks,
            "scope":"Current runtime configuration and its actual decision implementation. No registered strategy fingerprint."}
