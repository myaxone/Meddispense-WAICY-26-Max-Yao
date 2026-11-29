"""Checks whether the pill container is empty, using the robot's camera.

Put this file, pill_model.tflite, and labels.txt in the same folder as meddispense.py.

Uses a USB webcam (such as the Logitech C270) through OpenCV.

    python3 pill_check.py                        check the container once
    python3 pill_check.py --snapshot             save snapshot.jpg to check the camera view
    python3 pill_check.py --collect empty 20     take 20 training photos into photos/empty/
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODEL_FILE = HERE / "pill_model.tflite"
LABELS_FILE = HERE / "labels.txt"
IMG_SIZE = (224, 224)
CONFIDENCE_THRESHOLD = 0.85   # keep this the same as in the notebook

try:
    from ai_edge_litert.interpreter import Interpreter
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        import tensorflow as tf
        Interpreter = tf.lite.Interpreter

CLASS_NAMES = LABELS_FILE.read_text().split()
_interpreter = Interpreter(model_path=str(MODEL_FILE))
_interpreter.allocate_tensors()
_input = _interpreter.get_input_details()[0]
_output = _interpreter.get_output_details()[0]


CAMERA_INDEX = None   # None = find the USB webcam automatically; or set a number, e.g. 0
WARM_UP_FRAMES = 15   # the webcam adjusts its brightness over the first frames, so skip them


def open_camera():
    # Opens the USB webcam (e.g. the Logitech C270) with OpenCV.
    import cv2
    indexes = [CAMERA_INDEX] if CAMERA_INDEX is not None else range(10)
    for index in indexes:
        camera = cv2.VideoCapture(index, cv2.CAP_V4L2)
        if camera.isOpened() and camera.read()[0]:
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            return camera
        camera.release()
    raise RuntimeError("No webcam found. Is it plugged in? Try: ls /dev/video*")


def take_photo(camera=None):
    # Returns one RGB photo from the webcam as a numpy array.
    import cv2
    own_camera = camera is None
    if own_camera:
        camera = open_camera()
    try:
        for _ in range(WARM_UP_FRAMES if own_camera else 1):
            camera.read()
        ok, frame = camera.read()
        if not ok:
            raise RuntimeError("Couldn't read from the webcam.")
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finally:
        if own_camera:
            camera.release()


def collect_photos(label, count=20, seconds_between=2.0):
    # Saves training photos from the robot's own camera into photos/<label>/.
    # Move the container / pills a little between shots.
    import time
    from PIL import Image
    folder = HERE / "photos" / label
    folder.mkdir(parents=True, exist_ok=True)
    camera = open_camera()
    try:
        for _ in range(WARM_UP_FRAMES):
            camera.read()
        start = len(list(folder.glob("*.jpg")))
        for i in range(count):
            print(f"Photo {i + 1}/{count} in {seconds_between:.0f} s... (change something!)")
            time.sleep(seconds_between)
            path = folder / f"robot_{start + i:03d}.jpg"
            Image.fromarray(take_photo(camera)).save(path, quality=90)
            print("  saved", path)
    finally:
        camera.release()


def classify(photo):
    # Returns the 3 probabilities for one RGB photo (any size).
    from PIL import Image
    image = Image.fromarray(photo).convert("RGB").resize(IMG_SIZE)
    batch = np.expand_dims(np.asarray(image, dtype=np.float32), axis=0)
    _interpreter.set_tensor(_input["index"], batch)
    _interpreter.invoke()
    return _interpreter.get_tensor(_output["index"])[0]


def check_container(photo=None):
    # Returns (answer, confidence). answer is a class name or "unsure".
    probs = classify(take_photo() if photo is None else photo)
    best = int(np.argmax(probs))
    if probs[best] < CONFIDENCE_THRESHOLD:
        return "unsure", float(probs[best])
    return CLASS_NAMES[best], float(probs[best])


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "--collect":
        collect_photos(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20)
    elif len(sys.argv) >= 2 and sys.argv[1] == "--snapshot":
        from PIL import Image
        Image.fromarray(take_photo()).save(HERE / "snapshot.jpg")
        print("Saved snapshot.jpg. Check the container is in view and in focus.")
    else:
        answer, confidence = check_container()
        print(f"{answer} ({confidence:.0%} sure)")
