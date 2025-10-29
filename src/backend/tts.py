# src/backend/tts.py
import os
import io
import logging
from typing import Optional 


logger = logging.getLogger(__name__)

def synthesize_speech(text: str) -> bytes:
    """
    Synthesize speech from text.
    - If ELEVENLABS_API_KEY is set → use ElevenLabs (high quality)
    - Else → fallback to local pyttsx3 (offline, lower quality)
    Returns audio as bytes (MP3 if ElevenLabs, WAV if pyttsx3).
    """
    eleven_key: Optional[str] = os.getenv("ELEVENLABS_API_KEY")
    
    if eleven_key and eleven_key.strip():
        logger.info("Using ElevenLabs TTS")
        return _elevenlabs_tts(text, eleven_key)
    else:
        logger.info("Falling back to local pyttsx3 TTS")
        return _pyttsx3_tts(text)

# --- ElevenLabs Implementation ---
def _elevenlabs_tts(text: str, api_key: str) -> bytes:
    try:
        from elevenlabs import VoiceSettings
        from elevenlabs.client import ElevenLabs

        client = ElevenLabs(api_key=api_key)
        # Stream response and collect bytes
        audio_stream = client.text_to_speech.convert(
            voice_id="pNInz6obpgDQGcFmaJgB",  # Rachel (friendly, clear)
            output_format="mp3_22050_32",
            text=text,
            voice_settings=VoiceSettings(
                stability=0.7,
                similarity_boost=0.8,
                style=0.0,
                use_speaker_boost=True
            )
        )
        return b"".join(audio_stream)
    except Exception as e:
        logger.warning(f"ElevenLabs TTS failed: {e}. Falling back to pyttsx3.")
        return _pyttsx3_tts(text)

# --- Local pyttsx3 Implementation ---
def _pyttsx3_tts(text: str) -> bytes:
    try:
        import pyttsx3
        import wave
        import tempfile

        # Initialize engine
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)   # Words per minute
        engine.setProperty('volume', 1.0) # Volume 0-1

        # Save to temporary WAV file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp_path = tmp.name

        engine.save_to_file(text, tmp_path)
        engine.runAndWait()

        # Read file into bytes
        with open(tmp_path, "rb") as f:
            audio_bytes = f.read()

        # Clean up
        os.unlink(tmp_path)
        return audio_bytes

    except Exception as e:
        logger.error(f"pyttsx3 TTS failed: {e}")
        # Final fallback: return empty bytes (handled by frontend)
        return b""