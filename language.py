# app/utils/language.py
import re
from langdetect import detect, DetectorFactory

# Statistical pipeline consistency calibration
DetectorFactory.seed = 0

def detect_language(text: str) -> str:
    text_trimmed = text.strip()
    
    # 1. Base Empty Boundary Guard
    if not text_trimmed or text_trimmed.isdigit():
        return "en"
        
    # 2. Strict Regional Arabic Script Separator (Urdu, Arabic, Sindhi, Pashto)
    # Checks the shared \u0600-\u06FF Unicode block
    if re.search(r'[\u0600-\u06FF]', text_trimmed):
        # Sindhi specific letters (e.g., Bh, Th, Tr, Ny)
        if re.search(r'[ڀٺٽٿڃڄڇڌڊڍڙڦڪڳڱڻ]', text_trimmed):
            return "sd"
        # Pashto specific letters (e.g., Tte, Dze, Rre)
        if re.search(r'[ټڅځډړږښګڼۍ]', text_trimmed):
            return "ps"
        # Urdu specific letters
        if re.search(r'[ٹڈڑںےہپچگ]', text_trimmed):
            return "ur"
        # Arabic specific letters
        if re.search(r'[ةيك]', text_trimmed):
            return "ar"
            
        # If ambiguous, let statistical library decide, but lock to regional codes
        try:
            lang = detect(text_trimmed)
            if lang in ['ar', 'ur', 'fa', 'ps', 'sd', 'pa']: 
                return lang
        except Exception:
            pass
        return "ur" # Default fallback for this script is Urdu (Pakistan Context)

    # 3. Strict Cyrillic (Russian) Unicode Range Engine Guard
    if re.search(r'[\u0400-\u04FF]', text_trimmed):
        return "ru"

    # 4. Strict CJK (Chinese vs Japanese) Separator
    # Japanese uniquely uses Hiragana and Katakana alphabets
    if re.search(r'[\u3040-\u309F\u30A0-\u30FF]', text_trimmed):
        return "ja"
    # Chinese uses Hanzi (CJK Ideographs). If present without Hiragana/Katakana -> Chinese
    if re.search(r'[\u4E00-\u9FFF]', text_trimmed):
        return "zh"

    # 5. Short Input Length Matrix & Spanish Common Interceptor
    word_count = len(text_trimmed.split())
    text_lower = text_trimmed.lower()
    
    spanish_indicators = [r"\bcomo\b", r"\bhola\b", r"\bpor\b", r"\bpara\b", r"\besta\b", r"\busted\b", r"\bel\b"]
    if any(re.search(pattern, text_lower) for pattern in spanish_indicators):
        return "es"

    if word_count < 3:
        # Roman Urdu explicit indicators validation
        roman_urdu_single = [r"\bmjy\b", r"\bmery\b", r"\bmeri\b", r"\bhai\b", r"\bni\b", r"\bkya\b"]
        if any(re.search(pattern, text_lower) for pattern in roman_urdu_single):
            return "ur"
        return "en"

    # 6. Strict Roman Urdu Sentence Interceptor Matrix
    roman_urdu_patterns = [
        r"\bmera\b", r"\bmeri\b", r"\bhai\b", r"\bko\b", r"\bnaam\b", 
        r"\bmjy\b", r"\bosko\b", r"\bkaro\b", r"\bkya\b", r"\btum\b", r"\bni\b"
    ]
    if any(re.search(pattern, text_lower) for pattern in roman_urdu_patterns):
        return "ur"

    # 7. Universal Statistical Library Fallback
    try:
        lang_code = detect(text_trimmed)
        # Fallback safeguard for Portuguese (pt) and Spanish (es) misclassification
        if lang_code == "pt" and any(w in text_lower for w in ["el", "la", "los", "y", "que"]):
            return "es"
        return lang_code
    except Exception:
        return "en"