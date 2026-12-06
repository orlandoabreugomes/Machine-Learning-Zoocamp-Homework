"""Homework 9 - Questions 2-4: preprocess the sample image and run the model locally.

Run:
    python predict_local.py
"""

from io import BytesIO
from urllib import request

import numpy as np
import onnxruntime as ort
from PIL import Image


MODEL_PATH = "hair_classifier_v1.onnx"   # needs hair_classifier_v1.onnx.data in the same folder
IMAGE_PATH = "sample.jpeg"


def download_image(url):
    with request.urlopen(url, timeout=30) as response:
        return Image.open(BytesIO(response.read())).convert("RGB")


def prepare_image(image):
    image = image.resize((200, 200), Image.Resampling.BILINEAR)
    array = np.asarray(image, dtype=np.float32) / 255.0
    array = (array - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array(
        [0.229, 0.224, 0.225], dtype=np.float32
    )
    return np.transpose(array, (2, 0, 1))[None, ...]


# 1. Preprocess the sample image
image = Image.open(IMAGE_PATH).convert("RGB")
X = prepare_image(image)

print(f"tensor shape: {X.shape} | dtype: {X.dtype}")
print(f"first R value X[0, 0, 0, 0]: {X[0, 0, 0, 0]:.3f}")

# 2. Run the model
session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name
output_name = session.get_outputs()[0].name

output = session.run([output_name], {input_name: X})[0]
probability = float(output.reshape(-1)[0])

print(f"straight probability: {probability:.3f}")
