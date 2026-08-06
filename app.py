import os
import time

import cv2
import streamlit as st

from utils.predictor import ASLPredictor
from utils.history import PredictionHistory
from utils.screenshot import ScreenshotManager
from utils.speech import SpeechEngine
from utils.theme import set_theme
from utils.translator import Translator


# =========================================================
# Page Config
# =========================================================

st.set_page_config(
    page_title="ASL Sign Language Recognition",
    page_icon="🤟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load external stylesheet if present
if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# =========================================================
# Session State Init
# =========================================================

if "run" not in st.session_state:
    st.session_state.run = False

if "predictor" not in st.session_state:
    st.session_state.predictor = None

if "history" not in st.session_state:
    st.session_state.history = PredictionHistory(max_history=200)

if "screenshot_manager" not in st.session_state:
    st.session_state.screenshot_manager = ScreenshotManager(save_folder="screenshots")

if "speech_engine" not in st.session_state:
    st.session_state.speech_engine = None

if "sentence" not in st.session_state:
    st.session_state.sentence = ""

if "last_added_sign" not in st.session_state:
    st.session_state.last_added_sign = None

if "last_added_time" not in st.session_state:
    st.session_state.last_added_time = 0.0

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"


def get_predictor(threshold):
    if st.session_state.predictor is None:
        with st.spinner("Loading model..."):
            st.session_state.predictor = ASLPredictor(
                model_path="model/asl_alphabet_model.keras",
                hand_model_path="hand_landmarker.task",
                confidence_threshold=threshold
            )
    else:
        st.session_state.predictor.set_threshold(threshold)

    return st.session_state.predictor


def get_speech_engine(rate, volume, voice):
    if st.session_state.speech_engine is None:
        st.session_state.speech_engine = SpeechEngine(
            rate=rate,
            volume=volume,
            voice=voice
        )
    else:
        st.session_state.speech_engine.set_rate(rate)
        st.session_state.speech_engine.set_volume(volume)
        st.session_state.speech_engine.change_voice(voice)

    return st.session_state.speech_engine


# =========================================================
# Sidebar — Settings
# =========================================================

with st.sidebar:
    st.title("🤟 ASL Recognition")
    st.caption("Real-time American Sign Language detection")

    st.divider()

    theme_choice = st.selectbox("Theme", ["Dark", "Light"], index=0)
    st.session_state.theme = theme_choice
    set_theme(theme_choice)

    st.divider()

    st.subheader("Detection Settings")

    confidence_threshold = st.slider(
        "Confidence threshold",
        min_value=0.5,
        max_value=0.99,
        value=0.85,
        step=0.01
    )

    camera_index = st.number_input(
        "Camera index",
        min_value=0,
        max_value=5,
        value=0,
        step=1
    )

    st.divider()

    st.subheader("Speech Settings")

    enable_speech = st.checkbox("Enable speech output", value=False)
    speech_rate = st.slider("Speech rate", 80, 250, 150, 10)
    speech_volume = st.slider("Speech volume", 0.0, 1.0, 1.0, 0.1)
    speech_voice = st.selectbox("Voice", ["male", "female"])

    st.divider()

    st.subheader("Translation Settings")

    enable_translation = st.checkbox("Enable translation", value=False)
    languages = Translator.get_languages()
    target_lang_name = st.selectbox("Target language", list(languages.keys()))
    target_lang_code = languages[target_lang_name]

    st.divider()

    hold_time = st.slider(
        "Auto-add hold time (sec)",
        min_value=0.5,
        max_value=5.0,
        value=1.5,
        step=0.5,
        help="How long a sign must be held steady before it's added to the sentence."
    )


# =========================================================
# Header
# =========================================================

st.title("ASL Sign Language Recognition")
st.caption("Show a hand sign to the camera to detect the letter, build a sentence, and hear it spoken aloud.")

col_left, col_right = st.columns([1.3, 1])


# =========================================================
# Left Column — Camera + Controls
# =========================================================

with col_left:

    st.subheader("📷 Live Camera")

    control_col1, control_col2, control_col3 = st.columns(3)

    with control_col1:
        if st.button("▶️ Start Camera", use_container_width=True, disabled=st.session_state.run):
            st.session_state.run = True
            st.rerun()

    with control_col2:
        if st.button("⏹️ Stop Camera", use_container_width=True, disabled=not st.session_state.run):
            st.session_state.run = False
            st.rerun()

    with control_col3:
        take_screenshot = st.button("📸 Screenshot", use_container_width=True, disabled=not st.session_state.run)

    video_placeholder = st.empty()

    if not st.session_state.run:
        video_placeholder.info("Camera is stopped. Click **Start Camera** to begin.")


# =========================================================
# Right Column — Predictions, Sentence, History
# =========================================================

with col_right:

    st.subheader("🔤 Prediction")

    metric_col1, metric_col2, metric_col3 = st.columns(3)
    prediction_metric = metric_col1.empty()
    confidence_metric = metric_col2.empty()
    fps_metric = metric_col3.empty()

    prediction_metric.metric("Sign", "—")
    confidence_metric.metric("Confidence", "0%")
    fps_metric.metric("FPS", "0")

    st.divider()

    st.subheader("📝 Sentence Builder")

    sentence_box = st.empty()
    sentence_box.text_area(
        "Constructed sentence",
        value=st.session_state.sentence,
        height=100,
        key="sentence_display",
        disabled=True
    )

    sb_col1, sb_col2, sb_col3, sb_col4 = st.columns(4)

    with sb_col1:
        add_space = st.button("␣ Space", use_container_width=True)
    with sb_col2:
        backspace = st.button("⌫ Delete", use_container_width=True)
    with sb_col3:
        clear_sentence = st.button("🗑️ Clear", use_container_width=True)
    with sb_col4:
        speak_sentence = st.button("🔊 Speak", use_container_width=True)

    if add_space:
        st.session_state.sentence += " "
        st.rerun()

    if backspace:
        st.session_state.sentence = st.session_state.sentence[:-1]
        st.rerun()

    if clear_sentence:
        st.session_state.sentence = ""
        st.rerun()

    if speak_sentence and st.session_state.sentence.strip():
        engine = get_speech_engine(speech_rate, speech_volume, speech_voice)
        engine.speak(st.session_state.sentence)

    translated_output = st.empty()

    if enable_translation and st.session_state.sentence.strip():
        translator = Translator(target_language=target_lang_code)
        translated_text = translator.translate(st.session_state.sentence)
        translated_output.text_area(
            f"Translated ({target_lang_name})",
            value=translated_text,
            height=80,
            disabled=True
        )

    st.divider()

    st.subheader("📊 Session Stats")

    stat_col1, stat_col2 = st.columns(2)
    stat_col1.metric("Total predictions", st.session_state.history.total_predictions())
    stat_col2.metric("Unique signs", st.session_state.history.unique_predictions())

    stat_col3, stat_col4 = st.columns(2)
    stat_col3.metric("Avg confidence", f"{st.session_state.history.average_confidence()}%")
    stat_col4.metric("Max confidence", f"{st.session_state.history.max_confidence()}%")

    with st.expander("📜 Prediction History", expanded=False):
        st.dataframe(
            st.session_state.history.dataframe(),
            use_container_width=True,
            hide_index=True
        )

        if st.button("Clear History"):
            st.session_state.history.clear()
            st.rerun()


# =========================================================
# Screenshot Gallery
# =========================================================

with st.expander("🖼️ Screenshots", expanded=False):
    st.write(f"Total screenshots: {st.session_state.screenshot_manager.count()}")
    latest_shot = st.session_state.screenshot_manager.latest()
    if latest_shot:
        st.image(latest_shot, caption=os.path.basename(latest_shot), width=300)


# =========================================================
# Main Camera Loop
# =========================================================

if st.session_state.run:

    predictor = get_predictor(confidence_threshold)

    cap = cv2.VideoCapture(int(camera_index))

    if not cap.isOpened():
        st.error("Could not open camera. Check the camera index in the sidebar.")
        st.session_state.run = False
    else:
        try:
            while st.session_state.run:

                ret, frame = cap.read()

                if not ret:
                    st.error("Failed to read from camera.")
                    break

                frame = cv2.flip(frame, 1)

                result = predictor.predict(frame)

                annotated = predictor.draw(result)

                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                video_placeholder.image(annotated_rgb, channels="RGB", use_container_width=True)

                prediction = result["prediction"]
                confidence = result["confidence"]

                prediction_metric.metric("Sign", prediction)
                confidence_metric.metric("Confidence", f"{confidence*100:.1f}%")
                fps_metric.metric("FPS", result["fps"])

                st.session_state.history.add(prediction, confidence)

                # Auto-add to sentence when a sign is held steady
                if prediction not in ["Waiting...", "Unknown", "nothing", "del", "space"]:

                    now = time.time()

                    if prediction != st.session_state.last_added_sign:
                        st.session_state.last_added_sign = prediction
                        st.session_state.last_added_time = now
                    elif now - st.session_state.last_added_time >= hold_time:
                        st.session_state.sentence += prediction
                        sentence_box.text_area(
                            "Constructed sentence",
                            value=st.session_state.sentence,
                            height=100,
                            key=f"sentence_display_{now}",
                            disabled=True
                        )

                        if enable_speech:
                            engine = get_speech_engine(speech_rate, speech_volume, speech_voice)
                            engine.speak(prediction)

                        st.session_state.last_added_time = now

                elif prediction == "space":
                    st.session_state.sentence += " "
                    st.session_state.last_added_sign = prediction

                elif prediction == "del":
                    st.session_state.sentence = st.session_state.sentence[:-1]
                    st.session_state.last_added_sign = prediction

                if take_screenshot:
                    path = st.session_state.screenshot_manager.capture(annotated)
                    st.toast(f"Screenshot saved: {os.path.basename(path)}")
                    take_screenshot = False

                time.sleep(0.01)

        finally:
            cap.release()
            if st.session_state.predictor is not None:
                pass  # keep detector alive across reruns; released on app stop