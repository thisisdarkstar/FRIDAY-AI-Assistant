from backend.tools.registry import register_all_tools


def test_registered_tools_expose_risk_levels():
    registry = register_all_tools()

    assert registry.get("shutdown_pc").risk_level == "power"
    assert registry.get("delete_file").risk_level == "destructive"
    assert registry.get("type_text").risk_level == "sensitive_input"
    assert registry.get("press_hotkey").risk_level == "state_changing"


def test_safe_tools_keep_safe_default_risk():
    registry = register_all_tools()
    assert registry.get("get_time").risk_level == "safe"
