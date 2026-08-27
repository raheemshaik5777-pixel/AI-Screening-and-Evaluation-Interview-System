import numpy as np

from security_monitor import detect_faces


def test_face_detection_accepts_blank_frame():
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    processed, count = detect_faces(frame)

    assert processed.shape == frame.shape
    assert count == 0
