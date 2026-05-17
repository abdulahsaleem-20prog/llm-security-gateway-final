# app/pii/presidio_custom.py
import re

class PIIAnalyzer:
    def __init__(self, threshold=0.6):
        self.threshold = threshold
        self.cnic_context = ["cnic", "id card", "national id", "shanaxti"]
        self.student_context = ["student id", "registration", "roll number", "reg no", "bcs"]
        self.key_context = ["api key", "secret", "token", "key", "credentials"]
        self.phone_context = ["phone", "mobile", "number", "contact"]
        self.email_context = ["email", "mail", "address"]

    def analyze_and_mask(self, text: str, language: str = "en"):
        text_lower = text.lower()
        detected_entities = []
        has_secret = False
        safe_text = text

        # Phone Matches
        phone_matches = re.finditer(r"\b\d{4}-\d{7}\b|\b\d{11}\b", text)
        for match in phone_matches:
            val = match.group()
            score = 0.65
            if any(ctx in text_lower for ctx in self.phone_context):
                score = 0.85
            detected_entities.append({"type": "PHONE_NUMBER", "text": val, "score": score})
            safe_text = safe_text.replace(val, "<PHONE>")

        # Pakistani CNIC Matches
        cnic_matches = re.finditer(r"\b\d{5}-\d{7}-\d\b", text)
        for match in cnic_matches:
            val = match.group()
            score = 0.70
            if any(ctx in text_lower for ctx in self.cnic_context):
                score = 0.90
            detected_entities.append({"type": "PAK_CNIC", "text": val, "score": score})
            safe_text = safe_text.replace(val, "<CNIC>")

        # CUI Student ID Matching Matrix
        student_matches = re.finditer(r"\b[A-Za-z]{2}\d{2}-[A-Za-z]{3}-\d{3}\b", text)
        for match in student_matches:
            val = match.group()
            score = 0.70
            if any(ctx in text_lower for ctx in self.student_context):
                score = 0.95
            detected_entities.append({"type": "STUDENT_ID", "text": val, "score": score})
            safe_text = safe_text.replace(val, "<STUDENT_ID>")

        # Email Structures
        email_matches = re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text)
        for match in email_matches:
            val = match.group()
            score = 0.75
            if any(ctx in text_lower for ctx in self.email_context):
                score = 0.95
            detected_entities.append({"type": "EMAIL_ADDRESS", "text": val, "score": score})
            safe_text = safe_text.replace(val, "<EMAIL>")

        # Secrets & Cryptographic Keys Verification
        api_matches = re.finditer(r"\b(?:sk-)?[a-zA-Z0-9]{32,}\b", text)
        for match in api_matches:
            val = match.group()
            score = 0.60
            if any(ctx in text_lower for ctx in self.key_context):
                score = 0.85
                has_secret = True
            detected_entities.append({"type": "API_KEY", "text": val, "score": score})
            safe_text = safe_text.replace(val, "<API_KEY>")

        detected_entities = [e for e in detected_entities if e["score"] >= self.threshold]
        return detected_entities, safe_text, has_secret