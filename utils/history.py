from collections import deque, Counter
from datetime import datetime
import pandas as pd


class PredictionHistory:

    def __init__(self, max_history=100):

        self.history = deque(maxlen=max_history)

    def add(self, prediction, confidence):

        if prediction in [
            "Waiting...",
            "Unknown",
            "nothing"
        ]:
            return

        self.history.append({

            "Prediction": prediction,

            "Confidence": round(confidence * 100, 2),

            "Time": datetime.now().strftime("%H:%M:%S")

        })

    def clear(self):

        self.history.clear()

    def dataframe(self):

        if len(self.history) == 0:
            return pd.DataFrame(
                columns=[
                    "Prediction",
                    "Confidence",
                    "Time"
                ]
            )

        return pd.DataFrame(self.history)

    def latest(self):

        if not self.history:
            return None

        return self.history[-1]

    def prediction_counts(self):

        preds = [
            item["Prediction"]
            for item in self.history
        ]

        return Counter(preds)

    def average_confidence(self):

        if not self.history:
            return 0

        values = [
            item["Confidence"]
            for item in self.history
        ]

        return round(
            sum(values) / len(values),
            2
        )

    def max_confidence(self):

        if not self.history:
            return 0

        return max(
            item["Confidence"]
            for item in self.history
        )

    def min_confidence(self):

        if not self.history:
            return 0

        return min(
            item["Confidence"]
            for item in self.history
        )

    def total_predictions(self):

        return len(self.history)

    def unique_predictions(self):

        return len(

            self.prediction_counts()

        )

    def recent(self, n=10):

        return list(self.history)[-n:]

    def confidence_series(self):

        return [

            item["Confidence"]

            for item in self.history

        ]

    def export_dataframe(self):

        return self.dataframe().copy()