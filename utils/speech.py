import pyttsx3


class SpeechEngine:

    def __init__(self, rate=150, volume=1.0, voice="male"):

        self.engine = pyttsx3.init()

        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", volume)

        voices = self.engine.getProperty("voices")

        if voice.lower() == "female" and len(voices) > 1:
            self.engine.setProperty("voice", voices[1].id)
        else:
            self.engine.setProperty("voice", voices[0].id)

    def speak(self, text):

        """
        Speak the given text.
        """

        if text.strip():

            self.engine.stop()

            self.engine.say(text)

            self.engine.runAndWait()

    def stop(self):

        """
        Stop speaking immediately.
        """

        self.engine.stop()

    def set_rate(self, rate):

        """
        Change speaking speed.
        """

        self.engine.setProperty("rate", rate)

    def set_volume(self, volume):

        """
        Volume should be between 0.0 and 1.0
        """

        volume = max(0.0, min(1.0, volume))

        self.engine.setProperty("volume", volume)

    def change_voice(self, gender="male"):

        """
        Change voice.
        """

        voices = self.engine.getProperty("voices")

        if gender.lower() == "female" and len(voices) > 1:
            self.engine.setProperty("voice", voices[1].id)
        else:
            self.engine.setProperty("voice", voices[0].id)

    def is_busy(self):

        """
        Returns True if speaking.
        """

        return self.engine.isBusy()

    def save_to_file(self, text, filename):

        """
        Save speech as an audio file.
        """

        self.engine.save_to_file(text, filename)
        self.engine.runAndWait()