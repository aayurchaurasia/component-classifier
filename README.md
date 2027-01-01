# Electronic component classifier

Upload a photo of an electronic component, and this app tells you which of five types it most likely is: LED, microchip, solenoid, step-down transformer or transistor. It shows its top three guesses with a confidence for each.

The model is a ResNet-18 pretrained on ImageNet and fine-tuned on 1,236 component images. It classified 89.4% of the 263 test images correctly. See the [model card](MODEL_CARD.md) for its limits and known failures.

## Demo

The public link is coming soon.

![Screenshot of the app](images/app.png)

## Run it locally

You need Git and Python 3.12. The trained model (`model.pt`) is included, so you don't need the dataset or a GPU to run the app.

**Windows (PowerShell)**

```powershell
git clone https://github.com/aayurchaurasia/component-classifier.git
cd component-classifier
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

**Mac/Linux** (the Mac steps are untested)
These versions need an Apple silicon Mac with macOS 14 or later, and will probably not work on Intel Macs.

```bash
git clone https://github.com/aayurchaurasia/component-classifier.git
cd component-classifier
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

On Linux, the default PyTorch install includes several GB of GPU files. To get the smaller CPU-only version, run this before the `requirements.txt` line:

```bash
.venv/bin/python -m pip install torch==2.16.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
```

Open the local URL that the app prints, then upload a photo or click one of the examples.

To run the tests, use `.venv\Scripts\python -m pytest` on Windows or `.venv/bin/python -m pytest` on Mac/Linux.

## Results

Accuracy is measured on a separate test set, but 4 of its images are near-duplicates of training images (see [Known issues](#known-issues)). Image counts are after removing exact duplicates.

| Class | Test accuracy | Correct / test images | Training images | Validation images | Total images |
| --- | ---: | ---: | ---: | ---: | ---: |
| LED | 88.9% | 64 / 72 | 336 | 72 | 480 |
| microchip | 91.3% | 63 / 69 | 323 | 69 | 461 |
| solenoid | 91.5% | 43 / 47 | 222 | 48 | 317 |
| step-down-transformer | 85.2% | 52 / 61 | 286 | 61 | 408 |
| transistor | 92.9% | 13 / 14 | 69 | 15 | 98 |
| **Overall** | **89.4%** | **235 / 263** | **1,236** | **265** | **1,764** |

The transistor score is the least reliable: with only 14 test images, one mistake changes it by about 7 percentage points.

![Test set confusion matrix, with true classes as rows and predicted classes as columns](images/confusion_matrix.png)

The most common mistakes were calling a step-down transformer a solenoid (8 images) and calling an LED a solenoid (5 images).

### Known issues

- **Near-duplicates:** 4 test images (2 transistors and 2 step-down transformers) are near-duplicates of training images. Without them, accuracy is 89.2% (231/259) and transistor is 11/12. Cropped or rotated copies weren't checked for, so there may be more.
- **Wrong label:** at least one LED test image, `led_1_92.jpeg`, shows a cable instead of an LED.
- **Example images:** the 3 examples in the app come from the test set, so they aren't extra evidence of how well the model works.

## Retrain the model

1. Download the [Electronic Components dataset](https://www.kaggle.com/datasets/aryaminus/electronic-components) and put the images for the five classes in `data/raw/<class>/`, using the class names from the table above.
2. Run `prepare_data.py` with the virtual environment's Python. It skips unreadable files and exact duplicates, then splits each class 70/15/15 into `data/split/`. It replaces `data/split/` on every run.
3. Zip the `train`, `val` and `test` folders as `split.zip`, with those folders at the top level, and put the zip at the top level of your Google Drive.
4. Run `notebooks/train.ipynb` in Google Colab with a GPU.
5. Copy `best_model.pth` from `MyDrive/component-classifier/` to `model.pt` in this repository, and copy `class_names.json` from the same folder.

## What I'd improve

- **Cleaner test:** group near-duplicates before splitting, then retrain.
- **More unique images:** add more for every class. Transistor needs them most, with only 98 images compared with 480 for LED.
- **More varied backgrounds:** this should help stop the model from memorizing the surroundings instead of the component.
- **Unusual photos and other objects:** train on odd images and on things that aren't one of the five components. At the moment, the app labels a coin as a microchip with 80% confidence.

## Data and license

The images come from the [Electronic Components dataset](https://www.kaggle.com/datasets/aryaminus/electronic-components) by Sunim Acharya, licensed under GPL 2.

This project is also licensed under GPL 2. See [LICENSE](LICENSE).
