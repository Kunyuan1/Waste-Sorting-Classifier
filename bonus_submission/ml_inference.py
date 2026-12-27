"""Deep learning approach: predict the bin of one photo.

Loads the frozen MobileNetV2 with its ImageNet weights from the keras package
(not submitted, downloaded by keras on first use) and the trained layers from
head_hidden64.keras (submitted, written by ml_train.py), then predicts.

Run from this folder to predict the bin of test_sample.png:

    python ml_inference.py

Needs keras with the torch backend, as in Lab 4.

AI assistance: drafted with Claude (Anthropic), October-November 2026, from
the project's predict_test.py, then reviewed and verified by Kunyuan Hu.
"""

import os
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import numpy as np
from keras.applications.mobilenet_v2 import preprocess_input

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "test_sample.png"
WEIGHTS = HERE / "head_hidden64.keras"     # the trained layers

BINS = ["recycling", "organics", "garbage"]  # label 0, 1, 2, as in training
IMAGE_SIZE = 224                             # the size MobileNetV2 expects


def load_photo(path):
    """Prepare one photo exactly as in training: resize to 224 x 224 and scale
    pixels to -1..1. Shape (1, 224, 224, 3): a batch holding one photo."""
    img = keras.utils.load_img(path, target_size=(IMAGE_SIZE, IMAGE_SIZE))
    return preprocess_input(np.array([keras.utils.img_to_array(img)]))


def load_model():
    """The frozen MobileNetV2 followed by the trained layers, as one model."""
    base = keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False, weights="imagenet", pooling="avg")
    base.trainable = False
    head = keras.models.load_model(WEIGHTS)
    return keras.Sequential([base, head])


def predict(model, path):
    """The three bin probabilities for one photo, and the most likely bin."""
    probabilities = model.predict(load_photo(path), verbose=0)[0]
    return probabilities, BINS[int(np.argmax(probabilities))]


if __name__ == "__main__":
    model = load_model()
    probabilities, prediction = predict(model, SAMPLE)
    print(SAMPLE.name)
    for b, p in zip(BINS, probabilities):
        print(f"  {b:<10} {p:.3f}")
    print(f"prediction: {prediction}")
