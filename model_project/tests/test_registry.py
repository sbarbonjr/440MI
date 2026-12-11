import pytest

from batchguard import registry


def test_promote_and_rollback(tmp_path):
    first = registry.register("model-a", {}, tmp_path)
    second = registry.register("model-b", {}, tmp_path)
    registry.promote(first, tmp_path)
    registry.promote(second, tmp_path)
    assert registry.load_production(tmp_path)[0] == "model-b"
    assert registry.rollback(tmp_path) == first
    assert registry.load_production(tmp_path)[0] == "model-a"
    with pytest.raises(ValueError):
        registry.rollback(tmp_path)
