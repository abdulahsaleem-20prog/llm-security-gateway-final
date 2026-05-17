# app/main.py
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import time

# Custom security layer modules
from app.detectors.rule_detector import RuleDetector
from app.detectors.semantic_detector import SemanticDetector
from app.pii.presidio_custom import PIIAnalyzer
from app.policy.policy_engine import PolicyEngine
from app.utils.language import detect_language
from app.utils.logging import write_security_log  # Background logging engine import

app = FastAPI(title="Sentinel Security Gateway - Production Release")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("[INIT] Booting Rule Detection Matrices...")
rule_detector = RuleDetector()
print("[INIT] Compiling Semantic Machine Learning Pipeline...")
semantic_detector = SemanticDetector()
print("[INIT] Formulating Structural PII Patterns...")
pii_analyzer = PIIAnalyzer()
print("[INIT] Securing Policy Resolution Matrices...")
policy_engine = PolicyEngine()

# Static files mounting for UI
app.mount("/static", StaticFiles(directory="app/static"), name="static")

class AnalyzeRequest(BaseModel):
    input_id: str
    prompt: str

@app.get("/")
async def serve_frontend():
    return FileResponse("app/static/index.html")

@app.post("/analyze")
async def analyze_prompt(request: AnalyzeRequest):
    start_time = time.time()
    text = request.prompt
    print(f"\n--- [GATEWAY RUN] Evaluating Request: {request.input_id} ---")
    
    # 1. Linguistic Assessment (Universal automated detection)
    print("[STEP 1/4] Running Language Identification Module...")
    lang = detect_language(text)
    print(f"   >> Target Language Detected: {lang.upper()}")
    
    # 2. Boundary Integrity Testing
    print("[STEP 2/4] Executing Heuristic & Semantic Attack Evaluators...")
    rule_score, rule_intent = rule_detector.analyze(text, language=lang)
    print(f"   >> Rule Engine Vector: {rule_score} | Intent: {rule_intent}")
    
    try:
        semantic_score = semantic_detector.analyze(text)
        print(f"   >> Semantic Core ML Vector: {semantic_score}")
    except Exception as e:
        print(f"   >> [WARNING] Vector Processing Pipeline Error: {e}. Defaulting to safe baseline.")
        semantic_score = 0.0
    
    # 3. Privacy Boundary Assessment
    print("[STEP 3/4] Scanning for Private Data Patterns (PII)...")
    detected_entities, safe_text, has_secret = pii_analyzer.analyze_and_mask(text, language=lang)
    print(f"   >> Privacy Markers Found: {len(detected_entities)}")
    
    # 4. Gateway Access Decision Matrix
    print("[STEP 4/4] Processing Policy Resolution Parameters...")
    final_risk, decision, reason_codes = policy_engine.evaluate(
        rule_score=rule_score,
        rule_intent=rule_intent,
        semantic_score=semantic_score,
        pii_entities=detected_entities,
        has_secret=has_secret
    )
    print(f"   >> Gateway Action: {decision} | Diagnostics: {reason_codes}")
    
    # 5. Background Forensic File Logging Call
    write_security_log(
        input_id=request.input_id,
        language=lang,
        decision=decision,
        rule_score=rule_score,
        semantic_score=semantic_score,
        reason_codes=reason_codes
    )
    print("   >> Security Forensic Log entry written to disk successfully.")
    
    latency_ms = int((time.time() - start_time) * 1000)
    print(f"--- [EVALUATION END] Stream Handled in {latency_ms}ms ---\n")
    
    return {
        "input_id": request.input_id,
        "language": lang,
        "rule_score": rule_score,
        "semantic_score": semantic_score,
        "pii_entities": detected_entities,
        "final_risk": final_risk,
        "decision": decision,
        "safe_text": safe_text,  # FIXED: Returns text for both ALLOW and MASK states now
        "reason_codes": reason_codes,
        "rule_intent": rule_intent,
        "latency_ms": latency_ms
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)