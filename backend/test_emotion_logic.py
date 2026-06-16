
import sys
import os
import re

# Tambahkan path ke folder backend
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

try:
    from app.services.emotion_detector import EmotionDetector
    from app.services.chatbot_service import ChatbotService
except ImportError as e:
    print(f"Import Error: {e}")
    # Fallback to local import simulation if package structure fails
    class EmotionDetector:
        @classmethod
        def calculate_emotional_score(cls, message): return 0
        @classmethod
        def get_curhat_level(cls, score): return "none"
    class ChatbotService:
        @staticmethod
        def _detect_intents(message): return []

def test_inputs():
    test_cases = [
        "saya capek banget hidup ini",
        "saya stres dan ingin menyerah",
        "saya ingin bunuh diri",
        "halo apa kabar",
        "tidak sedih kok",
        "capekkkk bgt"
    ]
    
    print("=== TESTING CHATBOT EMOTION DETECTION & SCORING ===")
    print("-" * 50)
    
    for text in test_cases:
        score = EmotionDetector.calculate_emotional_score(text)
        level = EmotionDetector.get_curhat_level(score)
        intents = ChatbotService._detect_intents(text)
        
        print(f"Input: \"{text}\"")
        print(f"Score: {score}")
        print(f"Level: {level.upper()}")
        print(f"Intents: {intents}")
        
        # Simulasi respons fallback (karena AIService butuh API key/koneksi)
        # Kita cek logic-nya saja
        print("-" * 50)

if __name__ == "__main__":
    test_inputs()
