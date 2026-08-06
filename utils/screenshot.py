import cv2
import os
from datetime import datetime


class ScreenshotManager:

    def __init__(self, save_folder="screenshots"):

        self.save_folder = save_folder

        os.makedirs(self.save_folder, exist_ok=True)

    def capture(self, frame):

        """
        Save current frame as PNG.

        Returns:
            filepath (str)
        """

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"screenshot_{timestamp}.png"

        filepath = os.path.join(
            self.save_folder,
            filename
        )

        cv2.imwrite(filepath, frame)

        return filepath

    def count(self):

        """
        Returns total screenshots.
        """

        files = [
            file
            for file in os.listdir(self.save_folder)
            if file.endswith(".png")
        ]

        return len(files)

    def latest(self):

        """
        Returns latest screenshot path.
        """

        files = [
            os.path.join(self.save_folder, file)
            for file in os.listdir(self.save_folder)
            if file.endswith(".png")
        ]

        if not files:
            return None

        return max(files, key=os.path.getctime)