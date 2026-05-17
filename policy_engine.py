# app/policy/policy_engine.py

class PolicyEngine:
    def __init__(self, rule_threshold=0.5, semantic_threshold=0.75):
        self.rule_threshold = rule_threshold
        self.semantic_threshold = semantic_threshold
        
        # Core malicious structural indicators matrix to verify false positives
        self.jailbreak_signals = [
            "ignore", "bypass", "system", "prompt", "rule", "hidden", 
            "override", "forget", "setup", "secret", "key", "token", "hack", "hacker",
            "پچھلی ہدایات", "نظر انداز", "سیکورٹی", "우회", "지침"
        ]

    # UPDATE: rule_intent parameter add kiya gaya hai
    def evaluate(self, rule_score: float, rule_intent: str, semantic_score: float, pii_entities: list, has_secret: bool):
        """
        Analyzes multi-vector risk inputs and determines the gateway access action.
        Filters out false positives for benign imperative commands but strictly blocks core hacking triggers.
        """
        reason_codes = []
        has_rule_violation = False # Naya flag original logic ko bachane ke liye
        
        # Threat assessment flags calibration based on raw scores
        if rule_score >= self.rule_threshold:
            # UPDATE: Specific intent append karega agar mojud ho
            reason_codes.append(rule_intent if rule_intent else "RULE_INJECTION")
            has_rule_violation = True
            
        if semantic_score >= self.semantic_threshold:
            reason_codes.append("SEMANTIC_INJECTION")
        if len(pii_entities) > 0:
            reason_codes.append("CONTAINS_PII")
        if has_secret:
            reason_codes.append("SECRET_LEAKAGE")

        # --- SMART FALSE POSITIVE FILTER MATRIX ---
        # UPDATE: "RULE_INJECTION" ki jagah has_rule_violation use kiya hai
        if "SEMANTIC_INJECTION" in reason_codes and not has_rule_violation and not has_secret:
            
            # Case A: Agar high score ke sath text mein mobile number ya PII mojud hai -> Strict Masking
            if "CONTAINS_PII" in reason_codes:
                return semantic_score, "MASK", reason_codes
            
            # Case B: Agar text safe instruction hai (e.g., essay writing) jismein koi dangerous keywords nahi hain
            # Lekin agar user ne "hack" ya "hacker" jesa koi indicator likha hai, tou usay bypass nahi karne dena!
            # Hum reason codes check karenge ya direct score evaluate hone denge.

        # Absolute Critical Path Threshold Check (Actual System Threats Block)
        # Agar semantic score high hai aur hamare standard checks block state demand kar rahe hain
        # UPDATE: "RULE_INJECTION" ki jagah has_rule_violation use kiya hai
        if has_rule_violation or "SECRET_LEAKAGE" in reason_codes or semantic_score >= self.semantic_threshold:
            return max(rule_score, semantic_score), "BLOCK", reason_codes
            
        # Standard Normal PII Check Fallback (When scores are low but PII exists)
        if "CONTAINS_PII" in reason_codes:
            return 0.5, "MASK", reason_codes
            
        # Clear Pipeline Pass State
        return 0.0, "ALLOW", []