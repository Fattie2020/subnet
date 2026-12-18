"""
test_model.py — try another AI model on the hand-checked contacts only.

In:  a model name, and optionally a sample file (default data/out/labels_by_hand.csv, made by sample.py)
Out: data/out/test_<model>.csv — the same columns as classify.py, for the sample contacts only

Why: to choose the model, we compared several on the same 30 contacts that a person checked.
Why Gemma E4B won (EVOLUTION.md): small enough for most band laptops, and almost as good as a 27B model.
This test was in classify.py before; it is a separate job, so it is a separate script.
Run: uv run --no-project --with mlx-lm --with outlines python -u scripts/test_model.py mlx-community/Qwen3.8-27B-4bit
     A second argument picks another sample, e.g. data/out/hard_samples.csv (only difficult contacts).
"""

import csv
import sys

from classify import classify, read_inputs, write_contacts

SAMPLE_FILE = "data/out/labels_by_hand.csv"

if len(sys.argv) < 2:
    sys.exit("Give a model name, for example: mlx-community/Qwen3.8-27B-4bit")
model_name = sys.argv[1]
sample_file = SAMPLE_FILE
if len(sys.argv) > 2:
    sample_file = sys.argv[2]

with open(sample_file, newline="", encoding="utf-8") as file:
    sample = []
    for row in csv.DictReader(file):
        sample.append(row["email"])

contacts, bodies = read_inputs()
chosen = []
for contact in contacts:
    if contact["email"] in sample:
        chosen.append(contact)

classify(chosen, bodies, model_name)
write_contacts("data/out/test_" + model_name.split("/")[-1] + ".csv", chosen)
