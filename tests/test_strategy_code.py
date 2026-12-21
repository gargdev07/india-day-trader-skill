import hashlib
import pytest
from india_quant.ops import registry as ops_registry
from india_quant.ops.strategy_code import describe
from india_quant.strategy import registry


def test_every_strategy_has_exact_local_source_and_definition():
    for entry in ops_registry.catalog():
        result=describe(entry["key"])
        assert result["key"]==entry["key"] and result["blocks"]
        for block in result["blocks"]:
            assert block["path"].startswith("india_quant/")
            assert block["line"]>0
            assert block["sha256"]==hashlib.sha256(block["source"].encode()).hexdigest()
        if entry["version"]!="runtime":
            assert result["fingerprint"]==registry.REGISTRY[entry["key"]].DEFINITION.fingerprint()
            assert result["definition"]["entry"]==entry["entry"]
        else:
            assert result["definition"]["params"]==entry["params"]
            assert result["fingerprint"] is None


def test_runtime_rules_and_generated_variant_are_not_fabricated():
    orb=describe("intraday_orb@runtime")
    assert "No profit target" in orb["definition"]["exit"]
    assert any(x["name"]=="orb_volume_rule" for x in describe("intraday_orb_volume@runtime")["blocks"])
    assert any(x["name"]=="find_setups" for x in describe("breakout_20d@1")["blocks"])
    assert describe("breakout_20d@1")["generated"][0]["setup"]=="breakout_20d"
    with pytest.raises(ValueError):
        describe("../../config/secrets@runtime")
