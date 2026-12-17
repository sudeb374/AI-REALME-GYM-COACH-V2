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






from io import BytesIO
from gtts import gTTS


class TextToSpeech:
    def speak(self, text, lang="en"):
        cleaned = (text or "").strip()

        if not cleaned:
            return

        # 1111111111111111111111111111111111111111
        # FIX-14: Add timeout and safe TTS error handling

        try:
            buffer = BytesIO()

            gTTS(
                text=cleaned,
                lang=lang,
                timeout=8
            ).write_to_fp(buffer)

            buffer.seek(0)

            return buffer.read()

        except Exception as error:
            print(
                f"[TextToSpeech] Audio generation failed: "
                f"{type(error).__name__}"
            )
            return None

        # END FIX-14
        # 1111111111111111111111111111111111111111