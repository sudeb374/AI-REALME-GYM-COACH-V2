# from io import BytesIO
# from gtts import gTTS


# class TextToSpeech:
#     def speak(self, text, lang="en"):
#         cleaned = (text or "").strip()

#         if not cleaned:
#             return
        
#         buffer = BytesIO()

#         gTTS(text=cleaned, lang=lang).write_to_fp(buffer)

#         buffer.seek(0)

#         return buffer.read()






import os
import subprocess
import sys
import tempfile
from io import BytesIO
from gtts import gTTS


def detect_audio_format(audio_bytes):
    if isinstance(audio_bytes, (bytes, bytearray)) and bytes(audio_bytes[:4]) == b"RIFF":
        return "audio/wav"
    return "audio/mpeg"


class TextToSpeech:
    def __init__(self):
        self.last_format = "audio/mpeg"

    def _speak_macos_fallback(self, text):
        if sys.platform != "darwin":
            return None

        with tempfile.TemporaryDirectory() as tmpdir:
            aiff_path = os.path.join(tmpdir, "cue.aiff")
            wav_path = os.path.join(tmpdir, "cue.wav")
            say_proc = subprocess.run(
                ["/usr/bin/say", "-o", aiff_path, text],
                capture_output=True,
                timeout=6,
            )
            if say_proc.returncode != 0 or not os.path.exists(aiff_path):
                return None

            conv_proc = subprocess.run(
                ["/usr/bin/afconvert", "-f", "WAVE", "-d", "LEI16@22050", aiff_path, wav_path],
                capture_output=True,
                timeout=6,
            )
            if conv_proc.returncode != 0 or not os.path.exists(wav_path):
                return None

            with open(wav_path, "rb") as f:
                data = f.read()
            return data if data else None

    def speak(self, text, lang="en"):
        cleaned = (text or "").strip()

        if not cleaned:
            return None

        # 1111111111111111111111111111111111111111
        # FIX-14: Add timeout, safe TTS error handling, and offline macOS fallback

        try:
            buffer = BytesIO()

            gTTS(
                text=cleaned,
                lang=lang,
                timeout=8
            ).write_to_fp(buffer)

            buffer.seek(0)
            audio_bytes = buffer.read()
            if audio_bytes:
                self.last_format = "audio/mpeg"
                return audio_bytes

        except Exception as error:
            print(
                f"[TextToSpeech] gTTS failed, trying offline fallback: "
                f"{type(error).__name__}",
                flush=True,
            )

        try:
            fallback_bytes = self._speak_macos_fallback(cleaned)
            if fallback_bytes:
                self.last_format = "audio/wav"
                return fallback_bytes
        except Exception as error:
            print(
                f"[TextToSpeech] Fallback audio failed: "
                f"{type(error).__name__}",
                flush=True,
            )

        return None

        # END FIX-14
        # 1111111111111111111111111111111111111111