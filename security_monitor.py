from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import streamlit as st
import streamlit.components.v1 as components
from ultralytics import YOLO

from config import Config


@lru_cache(maxsize=1)
def get_phone_model() -> YOLO:
    """Load the YOLO model once per process."""
    model_path = Path(Config.MODEL_PATH)
    if not model_path.exists():
        raise FileNotFoundError(
            f"YOLO model not found at {model_path}. "
            "Place yolov8n.pt in the project root."
        )
    return YOLO(str(model_path))


@lru_cache(maxsize=1)
def get_face_cascade() -> cv2.CascadeClassifier:
    cascade = cv2.CascadeClassifier(Config.FACE_CASCADE_PATH)
    if cascade.empty():
        raise FileNotFoundError(
            f"Could not load face cascade: {Config.FACE_CASCADE_PATH}"
        )
    return cascade


def tab_switch_monitor() -> None:
    """Add browser-side interview integrity signals."""
    js_code = """
    <script>
    (() => {
      const doc = window.parent.document;
      if (doc.__aiInterviewMonitorInstalled) return;
      doc.__aiInterviewMonitorInstalled = true;

      const warn = (message) => window.alert(message);

      doc.addEventListener("copy", (event) => {
        event.preventDefault();
        warn("Copy is disabled during the interview.");
      });

      doc.addEventListener("paste", (event) => {
        event.preventDefault();
        warn("Paste is disabled during the interview.");
      });

      doc.addEventListener("contextmenu", (event) => {
        event.preventDefault();
        warn("Right-click is disabled during the interview.");
      });

      doc.addEventListener("visibilitychange", () => {
        if (doc.hidden) warn("Interview tab change detected.");
      });
    })();
    </script>
    """
    components.html(js_code, height=0)


def detect_faces(frame: Any) -> tuple[Any, int]:
    cascade = get_face_cascade()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(40, 40),
    )

    for x, y, width, height in faces:
        cv2.rectangle(frame, (x, y), (x + width, y + height), (0, 200, 0), 2)

    cv2.putText(
        frame,
        f"Faces: {len(faces)}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 0),
        2,
    )
    return frame, len(faces)


def detect_phone(frame: Any) -> tuple[Any, bool]:
    model = get_phone_model()
    results = model.predict(
        source=frame,
        conf=Config.PHONE_CONFIDENCE,
        verbose=False,
    )

    detected = False
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            label = model.names[class_id]
            confidence = float(box.conf[0])

            if label != "cell phone" or confidence < Config.PHONE_CONFIDENCE:
                continue

            detected = True
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
            cv2.putText(
                frame,
                f"PHONE {confidence:.0%}",
                (x1, max(25, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2,
            )

    if detected:
        cv2.putText(
            frame,
            "WARNING: PHONE DETECTED",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2,
        )

    return frame, detected


def monitor_frame(frame: Any) -> Any:
    """Run non-UI computer-vision monitoring on a webcam frame."""
    frame, _ = detect_faces(frame)
    frame, _ = detect_phone(frame)
    return frame
