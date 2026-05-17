from app.pii.presidio_custom import PIIAnalyzer

def test_composite_entity():
    analyzer = PIIAnalyzer()
    text = "My student ID is FA24-BCS-063 and email is aayan@test.com"
    entities, safe_text, has_secret = analyzer.analyze_and_mask(text)
    
    types = [e["type"] for e in entities]
    assert "COMPOSITE_STUDENT_CONTACT" in types
    assert "STUDENT_ID" in types
    assert "EMAIL_ADDRESS" in types