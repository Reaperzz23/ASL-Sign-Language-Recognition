import cv2
import time
import numpy as np
import mediapipe as mp

from keras.models import load_model

from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)


class ASLPredictor:

    CLASSES = [
        "A","B","C","D","E","F","G","H","I","J","K","L","M",
        "N","O","P","Q","R","S","T","U","V","W","X","Y","Z",
        "del","nothing","space"
    ]

    def __init__(
        self,
        model_path="model/asl_alphabet_model.keras",
        hand_model_path="hand_landmarker.task",
        confidence_threshold=0.85
    ):

        self.threshold = confidence_threshold

        self.model = load_model(model_path)

        options = HandLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=hand_model_path
            ),
            running_mode=RunningMode.IMAGE,
            num_hands=1
        )

        self.detector = HandLandmarker.create_from_options(options)

        self.prev_time = time.time()

    # -----------------------------------------
    # Prediction
    # -----------------------------------------

    def predict(self, frame):

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        result = self.detector.detect(mp_image)

        prediction = "Waiting..."
        confidence = 0.0

        bbox = None
        landmarks = None

        if result.hand_landmarks:

            landmarks = result.hand_landmarks[0]

            h, w, _ = frame.shape

            xs = [
                int(pt.x * w)
                for pt in landmarks
            ]

            ys = [
                int(pt.y * h)
                for pt in landmarks
            ]

            xmin = max(min(xs) - 30, 0)
            ymin = max(min(ys) - 30, 0)

            xmax = min(max(xs) + 30, w)
            ymax = min(max(ys) + 30, h)

            side = max(
                xmax - xmin,
                ymax - ymin
            )

            xmax = min(xmin + side, w)
            ymax = min(ymin + side, h)

            bbox = (
                xmin,
                ymin,
                xmax,
                ymax
            )

            roi = frame[
                ymin:ymax,
                xmin:xmax
            ]

            if roi.size != 0:

                roi = cv2.resize(
                    roi,
                    (64,64)
                )

                roi = roi.astype(
                    np.float32
                ) / 255.0

                roi = np.expand_dims(
                    roi,
                    axis=0
                )

                pred = self.model.predict(
                    roi,
                    verbose=0
                )[0]

                idx = np.argmax(pred)

                confidence = float(
                    pred[idx]
                )

                if confidence >= self.threshold:

                    prediction = self.CLASSES[idx]

                else:

                    prediction = "Unknown"

        current = time.time()

        fps = int(
            1 / (current - self.prev_time)
        ) if current != self.prev_time else 0

        self.prev_time = current

        return {

            "frame": frame,

            "prediction": prediction,

            "confidence": confidence,

            "bbox": bbox,

            "landmarks": landmarks,

            "fps": fps

        }
    # -----------------------------------------
    # Draw Prediction
    # -----------------------------------------

    def draw(self, result):

        frame = result["frame"]

        prediction = result["prediction"]
        confidence = result["confidence"]

        bbox = result["bbox"]
        landmarks = result["landmarks"]
        fps = result["fps"]

        # -----------------------------
        # Bounding Box
        # -----------------------------

        if bbox is not None:

            xmin, ymin, xmax, ymax = bbox

            cv2.rectangle(
                frame,
                (xmin, ymin),
                (xmax, ymax),
                (0, 255, 0),
                2
            )

        # -----------------------------
        # Landmarks
        # -----------------------------

        if landmarks is not None:

            h, w, _ = frame.shape

            for point in landmarks:

                x = int(point.x * w)
                y = int(point.y * h)

                cv2.circle(
                    frame,
                    (x, y),
                    4,
                    (0, 0, 255),
                    -1
                )

        # -----------------------------
        # Information Panel
        # -----------------------------

        overlay = frame.copy()

        cv2.rectangle(
            overlay,
            (10, 10),
            (320, 130),
            (0, 0, 0),
            -1
        )

        frame = cv2.addWeighted(
            overlay,
            0.45,
            frame,
            0.55,
            0
        )

        cv2.putText(
            frame,
            "Prediction",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            prediction,
            (170, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Confidence",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"{confidence*100:.2f}%",
            (170, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "FPS",
            (20, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            str(fps),
            (170, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 255),
            2
        )

        return frame

    # -----------------------------------------
    # Utility Methods
    # -----------------------------------------

    def set_threshold(self, value):

        self.threshold = value

    def get_threshold(self):

        return self.threshold

    def close(self):

        self.detector.close()