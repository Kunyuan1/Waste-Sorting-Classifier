"""Deep learning approach: training (not run by graders; the photos are not
submitted). This is the training code used for the project, with the two
steps from the project repository (extract_features.py, train.py) in one file.

Model architecture
------------------
    photo, resized to 224 x 224 x 3, pixels scaled to -1..1
      -> MobileNetV2, pretrained on ImageNet, FROZEN (weights never change),
         its 1,000-class output layer removed, last feature map averaged
      -> 1,280 numbers describing the photo
      -> Dense(64, relu)      hidden layer, trained from scratch
      -> Dense(3, softmax)    one probability per bin, trained from scratch

Only the last two layers are trained (82,179 weights). Because MobileNetV2 is
frozen, each photo always gives the same 1,280 numbers, so step 1 works them
out once and saves them, and step 2 trains on the saved numbers. Training
then takes seconds on a laptop CPU instead of hours.

Hyperparameters
---------------
    HIDDEN_UNITS   tuned: 0 (no hidden layer), 64 and 256 were tried, each
                   judged by macro-F1 on the 2,146 validation photos
                   (0.927, 0.946, 0.948). 64 was chosen: 256 was within the
                   0.01 margin set in advance, so the simpler model won.
    EPOCHS         20, LEARNING_RATE 0.001 (Adam): fixed, as in Lab 4.
    BATCH_SIZE     32: fixed (Lab 4 used 8).
The test set is never opened here.

    python ml_train.py

Reads data/splits/train.csv and val.csv from the project repository.
Writes, in approaches/deep_learning/ of the repository:
    features/train.npz, features/val.npz   the saved MobileNetV2 numbers
    curve_hidden64.png                      the training curve
    head_hidden64.keras                     the trained layers (the weight
                                            file submitted with ml_inference.py)

AI assistance: drafted with Claude (Anthropic), October 2026, based on the
author's Lab 4 MobileNetV2 code; combined into one file for the bonus report
(November 2026). Reviewed and run by Kunyuan Hu.
"""

import os
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from keras.applications.mobilenet_v2 import preprocess_input

# This file is in bonus_submission/; one .parent step up is the project.
ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "data" / "splits"
OUT = ROOT / "approaches" / "deep_learning"
FEATURES = OUT / "features"

BINS = ["recycling", "organics", "garbage"]  # label 0, 1, 2 throughout
IMAGE_SIZE = 224   # the size MobileNetV2 was trained on; our photos are 256

HIDDEN_UNITS = 64        # chosen on validation macro-F1 (tried 0, 64, 256)
EPOCHS = 20
LEARNING_RATE = 0.001
BATCH_SIZE = 32
FEATURE_BATCH = 64       # photos sent through MobileNetV2 at a time


# ---- Step 1: the frozen MobileNetV2 ----------------------------------------

def frozen_base():
    """MobileNetV2 with ImageNet weights, without its 1,000-class output layer.
    pooling="avg" averages the last feature map into one vector of 1,280."""
    base = keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False, weights="imagenet", pooling="avg")
    base.trainable = False  # frozen: its weights are never changed
    return base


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
    for start in range(0, len(paths), FEATURE_BATCH):
        batch = load_batch(paths[start:start + FEATURE_BATCH])
        outputs.append(base.predict(batch, verbose=0))
        print(f"  {split_name}: {min(start + FEATURE_BATCH, len(paths))}/{len(paths)}", end="\r")
    features = np.concatenate(outputs)
    print(f"\n  {split_name}: features {features.shape}, labels {labels.shape}")

    np.savez(FEATURES / f"{split_name}.npz", features=features, labels=labels,
             paths=np.array(paths))


def load(split_name):
    """The 1,280 numbers per photo and the correct bin (0, 1 or 2)."""
    data = np.load(FEATURES / f"{split_name}.npz")
    return data["features"], data["labels"]


# ---- Step 2: the trained layers --------------------------------------------

def build_model():
    layers = [keras.Input(shape=(1280,))]
    if HIDDEN_UNITS > 0:
        layers.append(keras.layers.Dense(HIDDEN_UNITS, activation="relu"))
    layers.append(keras.layers.Dense(3, activation="softmax"))  # new output layer
    model = keras.Sequential(layers)
    model.compile(optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
                  loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def f1_per_bin(guesses, answers):
    """F1 for each bin, worked out the same way as eval.py."""
    scores = []
    for b in range(3):
        hit = np.sum((guesses == b) & (answers == b))
        false_alarm = np.sum((guesses == b) & (answers != b))
        missed = np.sum((guesses != b) & (answers == b))
        precision = hit / (hit + false_alarm) if hit + false_alarm > 0 else 0.0
        recall = hit / (hit + missed) if hit + missed > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0
        scores.append(f1)
    return scores


def plot_curve(history, path):
    """Loss and accuracy per epoch, training vs validation (Lab 4 plotted
    accuracy only; loss is added here because it shows the overfitting)."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    for name, ax in [("loss", left), ("accuracy", right)]:
        ax.plot(history.history[name], label="training")
        ax.plot(history.history["val_" + name], label="validation")
        ax.set_xlabel("epoch")
        ax.set_ylabel(name)
        ax.legend()
    fig.suptitle(f"Hidden units: {HIDDEN_UNITS}")
    fig.tight_layout()
    fig.savefig(path)


def main():
    # Step 1, only if the MobileNetV2 numbers have not been saved yet.
    FEATURES.mkdir(parents=True, exist_ok=True)
    if not (FEATURES / "train.npz").exists() or not (FEATURES / "val.npz").exists():
        base = frozen_base()
        base.summary()
        for split_name in ["train", "val"]:
            extract(base, split_name)

    # Step 2.
    keras.utils.set_random_seed(211)  # same starting weights every run

    x_train, y_train = load("train")
    x_val, y_val = load("val")
    print(f"training photos {len(y_train)}, validation photos {len(y_val)}")

    model = build_model()
    model.summary()
    history = model.fit(x_train, y_train, validation_data=(x_val, y_val),
                        epochs=EPOCHS, batch_size=BATCH_SIZE, verbose=2)

    # argmax picks the bin with the highest probability for each photo.
    guesses = np.argmax(model.predict(x_val, verbose=0), axis=1)
    f1s = f1_per_bin(guesses, y_val)
    print(f"\nValidation, hidden units {HIDDEN_UNITS}")
    print(f"  macro-F1  {np.mean(f1s):.3f}")
    print(f"  accuracy  {np.mean(guesses == y_val):.3f}")
    for b, f1 in zip(BINS, f1s):
        print(f"  F1 {b:<10} {f1:.2f}")

    plot_curve(history, OUT / f"curve_hidden{HIDDEN_UNITS}.png")
    model.save(OUT / f"head_hidden{HIDDEN_UNITS}.keras")
    print(f"saved curve_hidden{HIDDEN_UNITS}.png and head_hidden{HIDDEN_UNITS}.keras")


if __name__ == "__main__":
    main()
