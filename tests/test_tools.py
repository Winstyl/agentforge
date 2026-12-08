import pytest
from agentforge.tools.registry import registry

def test_registry_empty():
    assert len(registry.list_tools()) == 0

def test_registry_duplicate_name():
    @registry.register("tool1", "desc1")
    def func1():
        return 1

    @registry.register("tool1", "desc2")
    def func2():
        return 2

    # Depending on implementation, it might overwrite or error.
    # Current implementation overwrites.
    assert registry.get_tool("tool1").description == "desc2"

def test_registry_execution_error():
    @registry.register("fail", "fails")
    def fail_func(x: int):
        raise ValueError("intentional failure")

    with pytest.raises(ValueError, match="intentional failure"):
        registry.execute("fail", {"x": 10})

def test_registry_missing_tool():
    with pytest.raises(ValueError, match="Tool 'nonexistent' not found."):
        registry.execute("nonexistent", {})
