"""Tests for app.py, using the real trained model."""

import pytest
import torch
from PIL import Image

import app


def test_model_output_shape_and_probabilities() -> None:
    """One image gives one row of five class probabilities that sum to 1."""
    # Not 224x224, so this also checks that preprocessing resizes the image.
    image = Image.new("RGB", (320, 200), color=(200, 30, 30))
    # The model expects a batch, so unsqueeze adds a batch dimension of size 1.
    batch = app.preprocess(image).unsqueeze(0)

    # inference_mode: gradients are only needed for training, so skip them.
    with torch.inference_mode():
        logits = app.model(batch)
    # Softmax: turns raw scores (logits) into probabilities that sum to 1.
    # dim=1 is the class dimension; dim=0 is the batch.
    probabilities = logits.softmax(dim=1)

    assert probabilities.shape == (1, 5)
    # Floating-point rounding means the sum is only approximately 1.
    assert probabilities.sum().item() == pytest.approx(1.0, abs=1e-5)


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("LED052.jpg", "LED"),
        ("microchip013.jpg", "microchip"),
        ("transistor_1_22.jpeg", "transistor"),
    ],
)
def test_example_images_are_classified_correctly(filename: str, expected: str) -> None:
    """Catches wrong weights or class names in the wrong order."""
    with Image.open(app.EXAMPLES_DIR / filename) as image:
        probabilities = app.predict(image)

    assert probabilities is not None
    # The predicted class is the one with the highest probability.
    assert max(probabilities, key=probabilities.get) == expected
