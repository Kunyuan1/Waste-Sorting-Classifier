"""Deep learning approach, step 2: train the new last layer on top of the
frozen MobileNetV2, using the numbers saved by extract_features.py.

Model (the part that is trained):
    1,280 MobileNetV2 numbers
      -> optional hidden layer of HIDDEN_UNITS units  (0 = no hidden layer)
      -> Dense(3, softmax): one probability per bin
    loss: sparse_categorical_crossentropy (labels 0, 1, 2)

HIDDEN_UNITS is the hyperparameter being tuned: more units means the model
can learn more complicated patterns, but also memorise the training photos
more easily. Each run is judged by macro-F1 on the VALIDATION photos.
The test set is never used here.

    python approaches/deep_learning/train.py

Writes a training curve and the trained layer to approaches/deep_learning/.

AI assistance: drafted with Claude (Anthropic), October 2026, based on the
author's Lab 4 code, then reviewed by Kunyuan Hu. See SOURCES.md section 8.
"""

import os
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
FEATURES = HERE / "features"

BINS = ["recycling", "organics", "garbage"]  # label 0, 1, 2 throughout

HIDDEN_UNITS = 64        # tried 0, 64 and 256; 64 chosen on validation macro-F1 (FINDINGS F20)
EPOCHS = 20
LEARNING_RATE = 0.001
BATCH_SIZE = 32


def load(split_name):
    """The 1,280 numbers per photo and the correct bin (0, 1 or 2)."""
    data = np.load(FEATURES / f"{split_name}.npz")
    return data["features"], data["labels"]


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
    """F1 for each bin, worked out the same way as submission/eval.py."""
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

    plot_curve(history, HERE / f"curve_hidden{HIDDEN_UNITS}.png")
    model.save(HERE / f"head_hidden{HIDDEN_UNITS}.keras")
    print(f"saved curve_hidden{HIDDEN_UNITS}.png and head_hidden{HIDDEN_UNITS}.keras")


if __name__ == "__main__":
    main()
