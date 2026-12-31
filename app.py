"""Gradio app that classifies photos of electronic components."""

import json
from collections.abc import Callable
from pathlib import Path

# Import spaces before torch: ZeroGPU has to patch CUDA before it is used.
try:
    import spaces
except ImportError:
    spaces = None

import gradio as gr
import torch
from PIL import Image
from torch import nn
from torchvision import models, transforms

APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "model.pt"
CLASSES_PATH = APP_DIR / "class_names.json"
EXAMPLES_DIR = APP_DIR / "examples"

TOP_K = 3
# ResNet-18 was pretrained on 224x224 ImageNet images.
IMAGE_SIZE = 224

# This must match eval_transform in notebooks/train.ipynb: a model is only
# reliable on inputs prepared the same way as the ones it was validated on.
preprocess = transforms.Compose(
    [
        # Resize the whole image without cropping, so component legs are kept.
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        # Normalization: shifts and scales each color channel, here with
        # ImageNet's mean and standard deviation.
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)


def gpu(function: Callable) -> Callable:
    """Apply @spaces.GPU, or do nothing if spaces is not installed."""
    return function if spaces is None else spaces.GPU(function)


def load_model(num_classes: int) -> nn.Module:
    """Return the fine-tuned ResNet-18 on the CPU, ready for predictions."""
    # model.pt is a state dict: only the learned weights, not the architecture.
    # So build the same network as in training, then fill in the weights.
    network = models.resnet18(weights=None)
    network.fc = nn.Linear(network.fc.in_features, num_classes)
    network.load_state_dict(torch.load(MODEL_PATH, map_location="cpu", weights_only=True))
    # Evaluation mode: batch normalization uses the statistics saved during
    # training instead of computing them from the single uploaded image.
    return network.eval()


# The model outputs one score per class, in the order of this list.
class_names: list[str] = json.loads(CLASSES_PATH.read_text(encoding="utf-8"))
model = load_model(len(class_names))


@gpu
# inference_mode: gradients are only needed for training, so skip them.
@torch.inference_mode()
def predict(image: Image.Image | None) -> dict[str, float] | None:
    """Return the confidence for each class, or None if there is no image."""
    if image is None:
        return None
    # ZeroGPU only provides a GPU while this function runs, so move here.
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # The model expects a batch, so unsqueeze adds a batch dimension of size 1.
    batch = preprocess(image.convert("RGB")).unsqueeze(0).to(device)
    logits = model.to(device)(batch)[0]
    # Softmax: turns raw scores (logits) into positive values that sum to 1.
    # They show the model's confidence, which is not a guarantee: an image of
    # something else entirely still gets split between the known classes.
    probabilities = logits.softmax(dim=0).tolist()
    return dict(zip(class_names, probabilities, strict=True))


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="Component photo"),
    outputs=gr.Label(num_top_classes=TOP_K, label="Top 3 classes"),
    examples=[[str(path)] for path in sorted(EXAMPLES_DIR.iterdir())],
    # Run examples on click, not at startup, when ZeroGPU has no GPU to offer.
    cache_examples=False,
    title="Electronic component classifier",
    description="Upload a photo of one of these: " + ", ".join(class_names) + ".",
    flagging_mode="never",
)


if __name__ == "__main__":
    demo.launch()
