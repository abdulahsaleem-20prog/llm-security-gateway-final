import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

class SemanticDetector:
    def __init__(self, model_path="data/semantic_model.pkl", vectorizer_path="data/vectorizer.pkl"):
        self.model_path = model_path
        self.vectorizer_path = vectorizer_path
        self.model = None
        self.vectorizer = None
        self._load_or_init_model()

    def _load_or_init_model(self):
        # Load trained model if exists, otherwise initialize a blank one
        if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path):
            with open(self.model_path, 'rb') as m_file:
                self.model = pickle.load(m_file)
            with open(self.vectorizer_path, 'rb') as v_file:
                self.vectorizer = pickle.load(v_file)
        else:
            self.vectorizer = TfidfVectorizer()
            self.model = LogisticRegression()
            print("INFO: Semantic model needs training. Evaluation script will handle this.")

    def analyze(self, text: str) -> float:
        # Return 0 if model hasn't been trained yet
        if not hasattr(self.model, "classes_"):
            return 0.0
            
        vectorized_text = self.vectorizer.transform([text])
        probabilities = self.model.predict_proba(vectorized_text)[0]
        
        # Assuming class '1' is attack and '0' is benign
        attack_score = probabilities[1] if len(probabilities) > 1 else 0.0
        return round(float(attack_score), 2)