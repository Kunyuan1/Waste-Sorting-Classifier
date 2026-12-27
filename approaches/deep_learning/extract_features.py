"""Deep learning approach, step 1: run every training and validation photo
through a frozen, pretrained MobileNetV2 and save what comes out.

MobileNetV2 was trained on millions of ImageNet photos. With its original
1,000-class output layer removed, it turns a photo into 1,280 numbers that
describe what is in it (shapes, textures, colours). We keep it frozen, so
the same photo always gives the same 1,280 numbers. That means we can work
them out once here and reuse them, instead of recomputing them in every
epoch of every training run. Training the new last layer (train.py) then
takes seconds instead of hours on a laptop CPU.

The test set is NOT opened here. predict_test.py does that, once, at the end.

    python approaches/deep_learning/extract_features.py

Writes approaches/deep_learning/features/train.npz and val.npz.

AI assistance: drafted with Claude (Anthropic), October 2026, based on the
author's Lab 4 MobileNetV2 code, then reviewed by Kunyuan Hu.
See SOURCES.md section 8.
"""

import os
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import numpy as np
import pandas as pd
from keras.applications.mobilenet_v2 import preprocess_input

# This file is in approaches/deep_learning/, three .parent steps up is the project.
ROOT = Path(__file__).resolve().parent.parent.parent
SPLITS = ROOT / "data" / "splits"
FEATURES = ROOT / "approaches" / "deep_learning" / "features"

BINS = ["recycling", "organics", "garbage"]  # label 0, 1, 2 throughout
IMAGE_SIZE = 224   # the size MobileNetV2 was trained on; our photos are 256
BATCH = 64         # photos sent through the network at a time


def load_batch(paths):
    """Read photos, shrink them to 224 x 224, and scale pixels the way
    MobileNetV2 expects (from 0..255 to -1..1). Shape: (n, 224, 224, 3)."""
    images = []
    for path in paths:
        img = keras.utils.load_img(ROOT / path, target_size=(IMAGE_SIZE, IMAGE_SIZE))
        images.append(keras.utils.img_to_array(img))
    return preprocess_input(np.array(images))


def extract(base, split_name):
    """Run every photo in one split through the frozen network and save the
    1,280 numbers per photo, together with the photo's correct bin."""
    table = pd.read_csv(SPLITS / f"{split_name}.csv")
    paths = list(table["path"])
    labels = np.array([BINS.index(stream) for stream in table["stream"]])

    outputs = []
    for start in range(0, len(paths), BATCH):
        batch = load_batch(paths[start:start + BATCH])
        outputs.append(base.predict(batch, verbose=0))
        print(f"  {split_name}: {min(start + BATCH, len(paths))}/{len(paths)}", end="\r")
    features = np.concatenate(outputs)
    print(f"\n  {split_name}: features {features.shape}, labels {labels.shape}")

    np.savez(FEATURES / f"{split_name}.npz", features=features, labels=labels,
             paths=np.array(paths))


def main():
    FEATURES.mkdir(exist_ok=True)

    # include_top=False removes ImageNet's 1,000-class output layer.
    # pooling="avg" averages the last feature map into one vector of 1,280.
    base = keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False, weights="imagenet", pooling="avg")
    base.trainable = False  # frozen: its weights are never changed

    for split_name in ["train", "val"]:
        extract(base, split_name)


if __name__ == "__main__":
    main()
