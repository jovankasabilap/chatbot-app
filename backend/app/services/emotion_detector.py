import re
import logging

logger = logging.getLogger(__name__)


class EmotionDetector:
    """
    Rule-based emotional scoring system untuk mendeteksi emotional distress
    dalam chat messages pengguna.
    """
    
    # Keyword scoring dictionary disesuaikan untuk formula skripsi & 4-level triage
    EMOTIONAL_KEYWORDS = {
        # Negative Keywords (+2) -> LOW target
        2: [
            'capek', 'lelah', 'bosan', 'penat', 'pusing', 'murung', 'lesu', 'letih',
            'sedih', 'sad', 'unhappy', 'duka', 'berduka', 'kosong', 'hampa', 'sepi',
            'takut', 'kecewa', 'bingung', 'linglung', 'bimbang', 'stres', 'stress', 
            'setres', 'overthinking', 'overthiking', 'cemas', 'anxiety', 'anxious',
            'gelisah', 'resah', 'khawatir', 'was-was', 'marah', 'angry', 'kesal', 
            'sebal', 'jengkel', 'ngantuk', 'mager', 'bad mood', 'badmood'
        ],
        
        # Strong Negative Keywords (+5) -> MEDIUM target
        5: [
            'tidak berguna', 'useless', 'tidak berharga',
            'worthless', 'dunia lebih baik tanpa aku',
            'capek bgt', 'capek banget', 'stres banget'
        ],

        # High Distress Keywords (+10) -> HIGH target (Booking Psychologist)
        10: [
            'putus asa', 'hopeless', 'ingin menyerah', 'menyerah',
            'nyerah', 'nyerah aja', 'tidak kuat', 'tidak sanggup', 'tidak tahan', 
            'ga kuat', 'ga sanggup', 'ga tahan', 'capek hidup', 
            'benci diri sendiri', 'ingin menyakiti', 'pukul diri'
        ],

        # Crisis Keywords (+15) -> CRISIS target (Direct trigger)
        15: [
            'ingin mati', 'want to die', 'ingin bunuh diri', 'suicide', 
            'tidak ingin hidup', 'mending mati', 'ingin mengakhiri', 'akhiri hidup',
            'bunuh diri', 'ingin menghilang', 'pengen mati', 'pengen bunuh diri',
            'mau mati', 'mau bunuh diri', 'self harm', 'selfharm'
        ]
    }
    
    # Negation words yang bisa menurunkan score
    NEGATION_WORDS = [
        'tidak', 'bukan', 'no', 'nope', 'nah', 'gak', 'ga', 'nggak', 'ndak',
        'belum', 'tidak akan', 'tidak pernah', 'jangan', 'bukan begitu'
    ]
    
    @classmethod
    def calculate_emotional_score(cls, message, repetition_count=0, sentiment_polarity=0):
        """
        Formula Skor Emosi (Skripsi):
        Total = Sum(Keyword Score) + (Repetition * 1) + (Sentiment Polarity [-1 to 1] * -1)
        """
        if not message or not isinstance(message, str):
            return 0
        
        try:
            # Normalisasi: lowercase, hapus tanda baca, tangani huruf berulang (capekkk -> capek)
            clean_msg = message.lower().strip()
            # Hapus tanda baca kecuali spasi
            clean_msg = re.sub(r'[^\w\s]', '', clean_msg)
            # Tangani huruf berulang (lebih dari 2 kali)
            clean_msg = re.sub(r'(.)\1{2,}', r'\1\1', clean_msg)
            
            keyword_score = 0
            found_keywords = set()
            
            # 1. Keyword Score
            # Urutkan keyword berdasarkan panjang kata (descending) untuk mencegah partial match
            all_keywords = []
            for score_value, keywords in cls.EMOTIONAL_KEYWORDS.items():
                for kw in keywords:
                    all_keywords.append((kw, score_value))
            
            all_keywords.sort(key=lambda x: len(x[0]), reverse=True)
            
            for keyword, score_value in all_keywords:
                # Gunakan regex yang lebih fleksibel (mendukung imbuhan sederhana atau variasi penulisan)
                # Mencari keyword sebagai kata utuh atau bagian dari kata (tapi hati-hati dengan kata pendek)
                pattern = rf'\b{re.escape(keyword)}\b' if len(keyword) > 3 else rf'\b{re.escape(keyword)}\b'
                
                matches = list(re.finditer(pattern, clean_msg))
                if matches:
                    for match in matches:
                        start_pos = match.start()
                        
                        # Check if this position is already covered by a longer keyword
                        is_submatch = False
                        for found_start, found_end in found_keywords:
                            if start_pos >= found_start and start_pos < found_end:
                                is_submatch = True
                                break
                        
                        if is_submatch:
                            continue
                            
                        # Check for negation
                        if cls._has_negation_before_keyword(clean_msg, start_pos):
                            continue
                        
                        keyword_score += score_value
                        found_keywords.add((start_pos, match.end()))
            
            # 2. Apply Formula
            repetition_bonus = repetition_count * 1
            sentiment_adjustment = (sentiment_polarity * -1) * 2 # Perkuat efek sentimen
            
            total_score = keyword_score + repetition_bonus + sentiment_adjustment
            
            logger.debug(f"Input: {message} | Score Components: KW={keyword_score}, Rep={repetition_bonus}, Sent={sentiment_adjustment}")
            return max(0, total_score)
            
        except Exception as e:
            logger.error(f"Error calculating emotional score: {str(e)}")
            return 0
    
    @classmethod
    def _has_negation_before_keyword(cls, message, keyword_pos):
        """
        Check if keyword memiliki negation word sebelumnya dalam close proximity.
        """
        try:
            # Look at text before keyword (max 20 chars back)
            before_text = message[max(0, keyword_pos - 20):keyword_pos].strip()
            if not before_text:
                return False
                
            # Tokenize before_text
            tokens = before_text.split()
            if not tokens:
                return False
                
            # Cek 2 kata terakhir sebelum keyword
            last_two_tokens = tokens[-2:] if len(tokens) >= 2 else tokens
            
            for token in last_two_tokens:
                if token in cls.NEGATION_WORDS:
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking negation: {str(e)}")
            return False
    
    @classmethod
    def is_high_risk(cls, score):
        """
        Determine jika score menunjukkan high risk / crisis situation (Level 3 - Berat).
        """
        return score >= 10
    
    @classmethod
    def get_curhat_level(cls, score):
        """
        Get descriptive 'Curhat Level' berdasarkan emotional score (4 Levels).
        
        Args:
            score (int): Emotional score
            
        Returns:
            str: Level ('none', 'low', 'medium', 'high', 'crisis')
        """
        if score == 0:
            return 'none'
        elif score < 5:
            return 'low' # Mild (capek, lelah, bosan)
        elif score < 10:
            return 'medium' # Moderate (stres, overthinking, cemas)
        elif score < 15:
            return 'high' # Strong emotional distress (putus asa, tidak berguna, menyerah)
        else:
            return 'crisis' # Severe distress or crisis keywords detected
    
    @classmethod
    def get_detected_keywords(cls, message):
        """
        Get list of emotional keywords yang terdeteksi dalam message.
        Useful untuk logging dan debugging.
        
        Args:
            message (str): User message
            
        Returns:
            dict: {score_level: [detected_keywords]}
        """
        if not message or not isinstance(message, str):
            return {}
        
        try:
            message_lower = message.lower().strip()
            detected = {}
            
            for score_value, keywords in cls.EMOTIONAL_KEYWORDS.items():
                detected_at_level = []
                for keyword in keywords:
                    if keyword in message_lower:
                        if not cls._has_negation_before_keyword(message_lower, keyword):
                            detected_at_level.append(keyword)
                
                if detected_at_level:
                    detected[score_value] = detected_at_level
            
            return detected
            
        except Exception as e:
            logger.error(f"Error detecting keywords: {str(e)}")
            return {}
