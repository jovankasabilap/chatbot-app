from flask import Blueprint, request, jsonify

from app.services.chatbot_service import ChatbotService
from app.services.faq_service import FAQService
from app.services.retrieval_service import RetrievalService
from app.services.ai_service import AIService
from app.services.emotion_detector import EmotionDetector
from app.models.emotion_log import EmotionLog
from app.extensions import db

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/chat', methods=['POST'])
def chat():
    data    = request.get_json()
    message = data.get('message', '').strip()
    memory  = data.get('memory', {})
    history = data.get('history', [])  # riwayat pesan [{role, content}]

    if not message:
        return jsonify({"msg": "Message is required"}), 400

    # ─────────────────────────────────────────────
    # LAPISAN 1 — Deteksi Emosi (prioritas pertama)
    # Harus dicek dulu sebelum apapun.
    # Kalau CRISIS, skip FAQ/KB dan langsung tangani darurat.
    # ─────────────────────────────────────────────
    emotion_score    = EmotionDetector.calculate_emotional_score(message)
    curhat_level_str = EmotionDetector.get_curhat_level(emotion_score)  # none/low/medium/high/crisis

    # Peta ke format label & angka yang dipakai ChatbotService & frontend
    level_map = {
        "none":   ("LOW",    0),
        "low":    ("LOW",    1),
        "medium": ("MEDIUM", 2),
        "high":   ("HIGH",   3),
        "crisis": ("CRISIS", 4),
    }
    emotion_label, emotion_num = level_map.get(curhat_level_str, ("LOW", 1))

    # ─────────────────────────────────────────────
    # LAPISAN 2 — FAQ (hanya kalau BUKAN krisis)
    # Kalau user tanya soal layanan / jam buka / identitas bot,
    # langsung balas tanpa perlu AI.
    # Dilewati kalau emosi HIGH atau CRISIS agar fokus pada kondisi user.
    # ─────────────────────────────────────────────
    if emotion_label not in ("HIGH", "CRISIS"):
        faq_result = FAQService.check_faq(message)
        if faq_result:
            return jsonify({
                "reply":   faq_result["message"],
                "emotion": emotion_label,
                "context": "faq",
                "source":  "faq",
                "memory":  memory,
            }), 200

    # ─────────────────────────────────────────────
    # LAPISAN 3 — Knowledge Base retrieval
    # Cari jawaban dari KB terverifikasi.
    # Hasilnya dijadikan konteks untuk AI, bukan langsung dibalas.
    # ─────────────────────────────────────────────
    kb_result       = RetrievalService.retrieve_from_kb(message)
    article_results = RetrievalService.retrieve_from_articles(message)

    # Susun konteks untuk AI dari KB + artikel
    services_info = ""
    if kb_result:
        services_info += f"[Info terverifikasi]: {kb_result['message']}\n"
    if article_results:
        for art in article_results[:2]:  # maksimal 2 artikel
            services_info += f"[Artikel relevan - {art.title}]: {art.excerpt}\n"

    # ─────────────────────────────────────────────
    # LAPISAN 4 — AI Layer
    # Kirim pesan + konteks KB ke AI.
    # Kalau AI gagal / tidak ada API key → fallback ke template statis.
    # ─────────────────────────────────────────────
    ai_result = AIService.get_response(
        message       = message,
        articles      = article_results,
        emotion_level = emotion_num,
        history       = history,
        services_info = services_info,
    )

    if ai_result and not ai_result.get("is_connection_error"):
        # AI berhasil → parse JSON dari AI (format: {"level": X, "natural_response": "..."})
        import json, re as _re
        raw_ai = ai_result.get("message", "")
        try:
            clean      = _re.sub(r"```(?:json)?|```", "", raw_ai).strip()
            parsed     = json.loads(clean)
            reply_text = parsed.get("natural_response", raw_ai)
        except Exception:
            reply_text = raw_ai  # kalau JSON tidak valid, pakai teks mentah

        source = "ai"
    else:
        # ─────────────────────────────────────────
        # FALLBACK — Template statis ChatbotService
        # Dipakai kalau AI tidak tersedia atau error koneksi.
        # ─────────────────────────────────────────
        detect_ctx = ChatbotService._detect_context(
            ChatbotService._normalize_text(message)
        )
        if detect_ctx == "general" and memory.get("last_context"):
            detect_ctx = memory["last_context"]

        reply_text = ChatbotService._generate_specific_response(
            emotion_label, detect_ctx, memory
        )
        source = "template"

    # ─────────────────────────────────────────────
    # Update memory untuk giliran berikutnya
    # ─────────────────────────────────────────────
    detect_ctx_final = ChatbotService._detect_context(
        ChatbotService._normalize_text(message)
    )
    if detect_ctx_final == "general" and memory.get("last_context"):
        detect_ctx_final = memory["last_context"]

    updated_memory = {
        "last_emotion":  emotion_label,
        "last_context":  detect_ctx_final,
        "last_response": reply_text,
    }

    # ─────────────────────────────────────────────
    # Simpan emotion log ke database
    # ─────────────────────────────────────────────
    try:
        log = EmotionLog(
            emotion_score = emotion_score,
            emotion_level = EmotionLog.map_risk_level_to_int(curhat_level_str),
        )
        db.session.add(log)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return jsonify({
        "reply":   reply_text,
        "emotion": emotion_label,      # LOW / MEDIUM / HIGH / CRISIS
        "context": detect_ctx_final,
        "source":  source,             # "faq" / "ai" / "template"
        "memory":  updated_memory,
    }), 200
