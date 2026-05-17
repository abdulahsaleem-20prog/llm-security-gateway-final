# app/utils/logging.py
import os
import datetime

# Project root ke andar 'logs' ka folder check aur create karna
LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)

LOG_FILE_PATH = os.path.join(LOGS_DIR, "gateway_security.log")

def write_security_log(input_id: str, language: str, decision: str, rule_score: float, semantic_score: float, reason_codes: list):
    """
    Background forensic log writer. 
    Yeh function har request ka complete data 'logs/gateway_security.log' file mein save karega.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    triggers_str = ", ".join(reason_codes) if reason_codes else "NONE"
    
    # Clean, scannable format for the log file
    log_line = (
        f"[{timestamp}] ID: {input_id} | LANG: {language.upper()} | "
        f"DECISION: {decision} | RULE_SCORE: {rule_score:.2f} | "
        f"SEMANTIC_SCORE: {semantic_score:.2f} | TRIGGERS: [{triggers_str}]\n"
    )
    
    # Append mode mein file ke andar writing execution
    try:
        with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[LOGGING ERROR] Failed to write security audit log to disk: {e}")