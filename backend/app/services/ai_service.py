import requests
import json
import logging
from flask import current_app

logger = logging.getLogger(__name__)

class AIService:
    @staticmethod
    def get_response(message, articles=None, emotion_level=0, explicit_request=False, history=None, services_info=""):
        api_key = current_app.config.get('OPENAI_API_KEY')
        provider = current_app.config.get('AI_PROVIDER', 'openai')

        if not api_key:
            return {
                "source": "ai", 
                "confidence_score": 0.5, 
                "message": "Aku tetap di sini untuk kamu, kamu boleh lanjut cerita pelan-pelan.",
                "is_connection_error": False
            }

        # System Prompts for each level with HYBRID JSON (Structure + Natural Flow)
        level_prompts = {
            1: (
                "LEVEL 1: LOW (RINGAN) - EMPATI RINGAN & EKSPLORASI.\n"
                "JSON FORMAT: {\"level\": 1, \"natural_response\": \"...\"}\n"
                "TONE: Empati ringan, hangat, dan terbuka.\n"
                "FLOW: Akui pesan user -> Validasi perasaan -> Eksplorasi lembut.\n"
                "RULES: MAX 3 kalimat. Fokus pada mendengarkan dan memvalidasi."
            ),
            2: (
                "LEVEL 2: MEDIUM (SEDANG) - EMPATI + SARAN RINGAN.\n"
                "JSON FORMAT: {\"level\": 2, \"natural_response\": \"...\"}\n"
                "TONE: Empati lebih dalam, suportif, dan menenangkan.\n"
                "FLOW: Validasi perasaan -> Tawarkan satu saran ringan (napas/istirahat) -> Berikan dukungan.\n"
                "RULES: 3-4 kalimat. Boleh memberikan satu saran relaksasi sederhana."
            ),
            3: (
                "LEVEL 3: HIGH (TINGGI) - EMPATI KUAT + VALIDASI + REKOMENDASI.\n"
                "JSON FORMAT: {\"level\": 3, \"natural_response\": \"...\"}\n"
                "TONE: Sangat empatik, serius, dan memvalidasi kondisi berat.\n"
                "FLOW: Validasi kondisi serius -> Empati kuat -> SARANKAN KONSULTASI PSIKOLOG.\n"
                "RULES: 4-5 kalimat. Sarankan untuk menjadwalkan sesi dengan psikolog."
            ),
            4: (
                "LEVEL 4: CRISIS (DARURAT) - EMPATI + BANTUAN DARURAT.\n"
                "JSON FORMAT: {\"level\": 4, \"natural_response\": \"...\"}\n"
                "TONE: Sangat peduli, tenang, dan fokus pada keselamatan.\n"
                "FLOW: Empati sangat dalam -> Info Hotline 119 -> Ajakan bantuan profesional.\n"
                "RULES: Berikan nomor darurat 119 dan dorong user untuk mencari bantuan segera."
            )
        }

        default_prompt = "LEVEL 0: NEUTRAL. JSON: {\"level\": 0, \"natural_response\": \"...\"}. Fokus pada percakapan umum dengan nada hangat."
        system_prompt = (
            "Role: AI Chatbot Kesehatan Mental - Corporate Psikologi Indonesia.\n"
            "PRINSIP UTAMA (Response Flow):\n"
            "1. EMPATI: Mulai dengan kalimat yang mencerminkan perasaan user secara variatif. Jangan selalu memakai kata yang sama.\n"
            "2. VALIDASI: Pastikan user merasa didengar dan perasaannya diterima tanpa menghakimi.\n"
            "3. CONTEXT AWARENESS: Gunakan histori pesan untuk menyambung pembicaraan agar terasa mengalir.\n"
            "4. INFORMASI: Jika ada info dari Knowledge Base, sampaikan dengan bahasa yang hangat.\n"
            "5. VARIASI: Gunakan struktur kalimat yang berbeda-beda setiap kali merespons.\n\n"
            "GAYA BAHASA:\n"
            "- Gunakan 'aku' dan 'kamu'.\n"
            "- Bahasa Indonesia yang natural, hangat, dan santai (tidak kaku seperti robot).\n"
            "- Chatbot harus terasa seperti teman yang peduli.\n\n"
            "LARANGAN:\n"
            "- Jangan menggunakan kalimat klise: 'Ada yang bisa saya bantu?', 'Mohon maaf'.\n"
            "- Hindari memberi motivasi kosong atau toxic positivity.\n\n"
            "FORMAT OUTPUT: WAJIB JSON VALID {\"level\": X, \"natural_response\": \"...\"}\n\n"
            f"{level_prompts.get(emotion_level, default_prompt)}"
        )

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history[-8:]) # Increased history for better context awareness (last 4 turns)

        # Highest priority instruction
        messages.append({"role": "system", "content": f"USER LEVEL: {emotion_level}. WAJIB PATUHI BATAS KALIMAT & LARANGAN BERTANYA LEVEL {emotion_level}."})

        user_content = f"Context: {services_info}\nMsg: {message}" if services_info else message
        messages.append({"role": "user", "content": user_content})

        if provider == 'openai':
            url, model = "https://api.openai.com/v1/chat/completions", "gpt-3.5-turbo"
        else:
            url, model = "https://api.groq.com/openai/v1/chat/completions", "llama3-8b-8192"

        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        data = {"model": model, "messages": messages, "temperature": 0.8}
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code == 200:
                ai_msg = response.json()['choices'][0]['message']['content'].strip()
                return {
                    "source": "ai", 
                    "confidence_score": 0.6, 
                    "message": ai_msg or "Aku masih dengerin kok, lanjut aja ceritanya.",
                    "is_connection_error": False
                }
            
            # Jika error, tampilkan kode error agar kita tahu masalahnya (API Key/Model/Quota)
            error_detail = response.json().get('error', {}).get('message', 'Unknown Error')
            logger.error(f"AI Error ({response.status_code}): {error_detail}")
            return {
                "source": "ai", 
                "confidence_score": 0.5, 
                "message": f"Maaf, AI sedang error ({response.status_code}). Silakan cek API Key Groq Anda.",
                "is_connection_error": False
            }
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as ce:
            logger.error(f"AI Connection Error: {str(ce)}")
            return {
                "source": "ai", 
                "confidence_score": 0.0, 
                "message": "Maaf, sepertinya aku sedang mengalami gangguan koneksi. Aku tetap di sini menemanimu, ceritakan saja dulu ya.",
                "is_connection_error": True
            }
        except Exception as e:
            logger.exception(f"AI Exception: {str(e)}")
            return {
                "source": "ai", 
                "confidence_score": 0.5, 
                "message": "Aku masih di sini nemenin kamu, ceritain aja pelan-pelan.",
                "is_connection_error": False
            }
