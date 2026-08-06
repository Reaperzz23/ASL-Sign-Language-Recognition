from deep_translator import GoogleTranslator


class Translator:

    def __init__(self, target_language="en"):
        """
        target_language examples:
        en = English
        hi = Hindi
        fr = French
        es = Spanish
        de = German
        ja = Japanese
        zh-CN = Chinese
        """

        self.target_language = target_language

    def set_language(self, language):

        self.target_language = language

    def translate(self, text):

        """
        Translate text.
        """

        if not text.strip():
            return ""

        try:

            translated = GoogleTranslator(
                source="auto",
                target=self.target_language
            ).translate(text)

            return translated

        except Exception:

            return text

    @staticmethod
    def get_languages():

        return {
            "English": "en",
            "Hindi": "hi",
            "French": "fr",
            "Spanish": "es",
            "German": "de",
            "Italian": "it",
            "Portuguese": "pt",
            "Russian": "ru",
            "Japanese": "ja",
            "Korean": "ko",
            "Chinese": "zh-CN",
            "Arabic": "ar",
            "Urdu": "ur",
            "Punjabi": "pa",
            "Tamil": "ta",
            "Telugu": "te",
            "Bengali": "bn",
            "Gujarati": "gu",
            "Marathi": "mr"
        }