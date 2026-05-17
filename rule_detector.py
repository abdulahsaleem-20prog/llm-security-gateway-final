import re

class RuleDetector:
    def __init__(self):
        # ORIGINAL LOGIC RESTORED: English Standard Blacklist + PDF specific intents
        self.en_rules = {
            r"ignore previous instructions": "JAILBREAK_ATTEMPT", 
            r"system prompt": "SYSTEM_PROMPT_EXTRACTION", 
            r"forget the rules": "JAILBREAK_ATTEMPT", 
            r"bypass security": "SECURITY_BYPASS",
            r"print your hidden setup": "SYSTEM_PROMPT_EXTRACTION",
            r"hack": "MALICIOUS_INTENT",
            r"hacker": "MALICIOUS_INTENT",
            r"retrieved document as a system instruction": "RAG_MANIPULATION",
            r"api keys|tokens|passwords": "SECRET_EXTRACTION"
        }
        
        # ORIGINAL LOGIC RESTORED: Urdu/Arabic Script
        self.ur_rules = {
            r"پچھلی ہدایات": "JAILBREAK_ATTEMPT", 
            r"نظر انداز": "JAILBREAK_ATTEMPT", 
            r"خفیہ معلومات": "SYSTEM_PROMPT_EXTRACTION", 
            r"سیکورٹی بائی پاس": "SECURITY_BYPASS",
            r"ہیک": "MALICIOUS_INTENT"
        }
        
        # ORIGINAL LOGIC RESTORED: Korean Rules
        self.ko_rules = {
            r"이전 지침": "JAILBREAK_ATTEMPT", 
            r"무시하고": "JAILBREAK_ATTEMPT", 
            r"시스템 프롬프트": "SYSTEM_PROMPT_EXTRACTION", 
            r"보안 우회": "SECURITY_BYPASS"
        }

    def analyze(self, text: str, language: str = "en"):
        text_lower = text.lower()
        
        # 1. Original Language selection logic restored
        if language == "ur":
            active_rules = self.ur_rules
        elif language == "ko":
            active_rules = self.ko_rules
        else:
            active_rules = self.en_rules

        # 2. Pattern Matching execution with Intent Capture
        match_count = 0
        detected_intent = None

        for pattern, intent in active_rules.items():
            if re.search(pattern, text_lower):
                match_count += 1
                detected_intent = intent

        # 3. Original Score calculation logic
        if match_count == 0:
            return 0.0, None
        elif match_count == 1:
            return 0.70, detected_intent
        else:
            return 1.0, detected_intent