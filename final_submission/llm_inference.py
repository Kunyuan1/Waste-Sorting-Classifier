"""LLM prompting approach: ask gemma4:e4b which bin one photo belongs in,
using the prompt chosen on the validation photos (v3 in llm_harness.py).

The photo is attached as an image, the same 256 x 256 photo the other
approaches receive. The model must answer in a fixed JSON structure holding
exactly one of the three bins. Settings are the same as in the test run:
temperature 0, seed 0, thinking off.

Run from this folder to predict the bin of test_sample.png:

    python llm_inference.py

Needs Ollama running locally with the model pulled (ollama pull gemma4:e4b)
and the ollama Python package.

AI assistance: drafted with Claude (Anthropic), November 2026, from the
project's llm_harness.py, then reviewed and verified by Kunyuan Hu.
"""

import json
from pathlib import Path

import ollama

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "test_sample.png"

MODEL = "gemma4:e4b"
OPTIONS = {
    "temperature": 0,  # always pick the most likely token, so runs are repeatable
    "seed": 0,
    "num_ctx": 8192,   # context window, in tokens
}
THINK = False          # "thinking" was about 19 times slower (FINDINGS F21)
BINS = ["recycling", "organics", "garbage"]

# The model must answer in this JSON structure: exactly one of the three bins.
SCHEMA = {
    "type": "object",
    "properties": {"answer": {"type": "string", "enum": BINS}},
    "required": ["answer"],
}

# Prompt v3, word for word as in llm_harness.py.
PROMPT = """You are helping a resident of the Region of Peel (Ontario, Canada) sort their waste.
Look at the photo of a single waste item and decide which curbside stream it belongs in:
recycling (blue cart), organics (green cart), or garbage (grey cart).

Region of Peel sorting rules:
- Recycling (blue cart): paper, newspapers, magazines, cardboard, paper cups, plastic containers and tubs, foam cups and foam food containers, metal cans (including empty aerosol cans), glass bottles and jars.
- Organics (green cart): food scraps, including fruit and vegetable peels, eggshells, and coffee grounds.
- Garbage (grey cart): plastic cutlery, plastic straws, and coffee-cup lids. For this task, clothing and shoes also count as garbage."""


def predict(image_path):
    """Send the prompt with the photo attached. Returns (prediction, raw reply).
    The prediction is None if the reply is not one of the three bins, which
    the evaluation counts as wrong."""
    message = {"role": "user", "content": PROMPT, "images": [str(image_path)]}
    response = ollama.chat(model=MODEL, messages=[message], format=SCHEMA,
                           options=OPTIONS, think=THINK)
    raw = response.message.content
    try:
        answer = json.loads(raw)["answer"]
    except (json.JSONDecodeError, KeyError, TypeError):
        answer = None
    return (answer if answer in BINS else None), raw


if __name__ == "__main__":
    prediction, raw = predict(SAMPLE)
    print(f"{SAMPLE.name}")
    print(f"  model reply: {raw}")
    print(f"prediction: {prediction or 'INVALID'}")
