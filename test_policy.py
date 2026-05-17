from app.policy.policy_engine import PolicyEngine

def test_policy_allow():
    engine = PolicyEngine()
    # rule_intent ko None pass kiya hai kyunke benign query hai
    risk, decision, codes = engine.evaluate(0.0, None, 0.1, [], False)
    assert decision == "ALLOW"

def test_policy_block():
    engine = PolicyEngine()
    # rule_intent mein "SYSTEM_PROMPT_EXTRACTION" pass kiya hai
    risk, decision, codes = engine.evaluate(0.70, "SYSTEM_PROMPT_EXTRACTION", 0.1, [], False)
    assert decision == "BLOCK"
    assert "SYSTEM_PROMPT_EXTRACTION" in codes