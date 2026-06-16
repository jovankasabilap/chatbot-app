import random
import re
import logging

logger = logging.getLogger(__name__)

class ChatbotService:
    # 1. CONTEXT MAPPING
    CONTEXT_KEYWORDS = {
        "work": ["kerja", "kantor", "atasan", "bos", "pekerjaan", "lembur", "proyek"],
        "relationship": ["teman", "pacar", "dikhianati", "mantan", "kekasih", "putus"],
        "family": ["orang tua", "orangtuaku", "ibu", "ayah", "mama", "papa", "rumah"],
        "academic": ["kuliah", "tugas", "skripsi", "dosen", "kampus", "nilai"],
        "self": ["gagal", "tidak berguna", "minder", "insecure", "diriku", "lebih baik dari", " dibanding", " dibanding aku"]
    }

    # 2. CRISIS KEYWORDS (HIGHEST PRIORITY)
    CRISIS_KEYWORDS = ["bunuh diri", "ingin mati", "tidak mau hidup", "mengakhiri hidup", "mengkhiri hidup"]

    # 3. RESPONSE TEMPLATES BY EMOTION LEVEL AND CONTEXT
    # Setiap response memiliki struktur: Empathy + Context + Validation + Question (Maks 4 kalimat)
    RESPONSE_TEMPLATES = {
        "CRISIS": {
            "general": [
                {
                    "empathy": "Aku sangat khawatir dengan apa yang kamu rasakan saat ini.",
                    "context": "Perasaan ini sangat berat dan kamu tidak harus menghadapinya sendirian.",
                    "validation": "Sangat penting untuk segera mencari bantuan dari orang terpercaya atau tenaga profesional.",
                    "question": "Apakah ada seseorang yang bisa kamu hubungi sekarang?"
                },
                {
                    "empathy": "Terima kasih sudah mau jujur dengan apa yang kamu rasakan. Aku sangat peduli dengan keselamatanmu.",
                    "context": "Pikiran untuk menyakiti diri sendiri menunjukkan betapa dalamnya rasa sakit yang kamu tanggung.",
                    "validation": "Kamu berhak mendapatkan bantuan dan dukungan profesional untuk melewati masa sulit ini.",
                    "question": "Maukah kamu berjanji untuk tetap aman dan mencari bantuan profesional segera?"
                }
            ]
        },
        "HIGH": {
            "self": [
                {
                    "empathy": "Aku bisa merasakan perasaan itu pasti berat.",
                    "context": "Merasa tidak berguna atau membandingkan diri dengan orang lain memang bisa sangat menyakitkan.",
                    "validation": "Wajar kalau kamu merasa seperti itu.",
                    "question": "Apa yang membuat kamu mulai merasa seperti itu?"
                },
                {
                    "empathy": "Kedengarannya ini benar-benar berat buat kamu.",
                    "context": "Ketika kita merasa orang lain lebih baik, kita bisa jadi meragukan diri sendiri.",
                    "validation": "Perasaan seperti itu sangat manusiawi.",
                    "question": "Dalam situasi apa kamu paling sering merasa seperti ini?"
                }
            ],
            "work": [
                {
                    "empathy": "Itu pasti terasa sangat melelahkan buat kamu.",
                    "context": "Ketika atasan atau pekerjaan menuntut banyak hal, tekanan mental bisa jadi sangat berat.",
                    "validation": "Wajar banget kalau kamu merasa stres atau kewalahan menghadapi situasi di kantor.",
                    "question": "Bagian mana dari tuntutan pekerjaan ini yang paling membuat kamu merasa tertekan?"
                }
            ],
            "general": [
                {
                    "empathy": "Aku benar-benar merasakan apa yang sedang kamu lalui saat ini.",
                    "context": "Kondisi yang sedang kamu hadapi memang bukan hal yang mudah untuk dilewati sendiri.",
                    "validation": "Tidak apa-apa jika saat ini kamu merasa sedang tidak baik-baik saja.",
                    "question": "Apa hal spesifik yang paling membebani pikiranmu hari ini?"
                }
            ]
        },
        "MEDIUM": {
            "general": [
                {
                    "empathy": "Kedengarannya ada hal yang cukup mengganggu perasaanmu.",
                    "context": "Perasaan sedih seperti itu sangat wajar dalam situasi yang kamu lalui.",
                    "validation": "Kadang membantu untuk membicarakannya agar bebanmu sedikit berkurang.",
                    "question": "Mau cerita apa yang membuat kamu merasa sedih atau tidak nyaman hari ini?"
                },
                {
                    "empathy": "Aku bisa merasakan ada rasa tidak enak yang sedang kamu pendam di hati.",
                    "context": "Sangat normal untuk merasa emosional ketika menghadapi masalah yang pelik.",
                    "validation": "Jangan ragu untuk menumpahkan apa yang kamu rasakan, aku siap mendengarkan.",
                    "question": "Sejak kapan kamu mulai merasa sedih seperti ini?"
                }
            ],
            "family": [
                {
                    "empathy": "Aku mengerti, masalah dengan keluarga seringkali menjadi beban yang paling berat.",
                    "context": "Menghadapi situasi di rumah atau tekanan dari orang tua memang sangat menantang.",
                    "validation": "Wajar kalau kamu merasa sedih atau tertekan karena kondisi di rumah sedang tidak baik.",
                    "question": "Apa yang biasanya terjadi saat kamu sedang berselisih dengan orang tua?"
                }
            ]
        },
        "LOW": {
            "general": [
                {
                    "empathy": "Kedengarannya kamu lagi cukup lelah hari ini.",
                    "context": "Wajar kalau kamu merasa capek setelah aktivitas yang padat seharian.",
                    "validation": "Mungkin kamu bisa istirahat sejenak untuk mengembalikan energimu.",
                    "question": "Apa yang biasanya bikin kamu merasa lebih rileks saat sedang merasa lelah?"
                },
                {
                    "empathy": "Aku dengar kamu sedang merasa sedikit penat ya.",
                    "context": "Rasa lelah itu pertanda bahwa tubuh dan pikiranmu butuh waktu untuk jeda sejenak.",
                    "validation": "Tidak apa-apa untuk tidak produktif selama beberapa saat agar kamu bisa pulih.",
                    "question": "Ada hal seru yang ingin kamu lakukan nanti untuk menyegarkan pikiranmu?"
                }
            ]
        }
    }

    @staticmethod
    def _normalize_text(text):
        text = text.lower()
        # Typo Handling
        typos = {
            "caepe": "capek", "cape": "capek",
            "negrasa": "merasa", "mgrasa": "merasa",
            "khiantai": "khianati", "dkhianati": "dikhianati",
            "ortu": "orang tua", "orangtuaku": "orang tua",
            "ga berguna": "tidak berguna", "g berguna": "tidak berguna"
        }
        for typo, correct in typos.items():
            text = text.replace(typo, correct)
        return text

    @staticmethod
    def process_message(message, memory=None):
        if memory is None:
            memory = {
                "last_emotion": "",
                "last_context": "",
                "last_response": ""
            }
        return ChatbotService.process_user_input(message, memory)

    @staticmethod
    def process_user_input(text, memory):
        # 1. Normalize
        normalized_text = ChatbotService._normalize_text(text)
        
        # 2. Detect Emotion (CRISIS Priority inside)
        emotion_level, score = ChatbotService._detect_emotion(normalized_text)
        
        # 3. Detect Context
        current_context = ChatbotService._detect_context(normalized_text)
        
        # Context Persistence
        if current_context == "general" and memory.get("last_context"):
            current_context = memory.get("last_context")
        
        # 4 & 5. Select Template & Avoid Repetition
        response_text = ChatbotService._generate_specific_response(emotion_level, current_context, memory)
        
        # 6. Update Memory
        updated_memory = {
            "last_emotion": emotion_level,
            "last_context": current_context,
            "last_response": response_text
        }
        
        return {
            "reply": response_text,
            "emotion": emotion_level,
            "context": current_context,
            "memory": updated_memory
        }

    @staticmethod
    def _detect_emotion(text):
        text_lower = text.lower()
        
        # 1. CRISIS PRIORITY (Highest Priority)
        if any(w in text_lower for w in ChatbotService.CRISIS_KEYWORDS):
            return "CRISIS", 100
            
        # 2. HIGH
        if any(w in text_lower for w in ["gagal", "tidak berguna", "ga berguna", "hancur", "kecewa berat"]):
            return "HIGH", 70
            
        # 3. MEDIUM (Sedih/Emosional)
        if any(w in text_lower for w in ["sedih", "marah", "takut", "kecewa", "bingung"]):
            return "MEDIUM", 40
            
        # 4. LOW (Capek/Lelah)
        if any(w in text_lower for w in ["capek", "lelah", "bosan", "pusing", "penat"]):
            return "LOW", 20
            
        return "LOW", 10 # Default fallback

    @staticmethod
    def _detect_context(text):
        for context, keywords in ChatbotService.CONTEXT_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return context
        return "general"

    @staticmethod
    def _generate_specific_response(level, context, memory):
        level_templates = ChatbotService.RESPONSE_TEMPLATES.get(level, ChatbotService.RESPONSE_TEMPLATES["LOW"])
        templates = level_templates.get(context, [])
        
        # Fallback to general in the same level
        if not templates:
            templates = level_templates.get("general", [])
            
        if not templates:
            return "Aku di sini mendengarkanmu. Ceritakan saja lebih lanjut apa yang kamu rasakan."

        last_resp = memory.get("last_response", "")
        filtered = [t for t in templates if ChatbotService._assemble(t) != last_resp]
        
        selected = random.choice(filtered if filtered else templates)
        return ChatbotService._assemble(selected)

    @staticmethod
    def _assemble(t):
        return f"{t['empathy']} {t['context']} {t['validation']} {t['question']}"
