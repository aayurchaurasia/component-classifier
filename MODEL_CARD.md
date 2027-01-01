# Model card: electronic component classifier

This model takes a photo of an electronic component and returns a confidence for each of five classes: `LED`, `microchip`, `solenoid`, `step-down-transformer` and `transistor`. It is a ResNet-18 pretrained on ImageNet and fine-tuned on component images. The weights are in `model.pt`.

For setup and the app, see the [README](README.md). This project, including the model, is licensed under GPL 2. See [LICENSE](LICENSE).

## Intended use

The model is meant for photos showing one of the five component types, through the app in this repository. Treat its answer as a suggestion to check, not as an identification.

**It always picks one of the five classes, even when the photo shows something else.** It has no "none of these" or "not sure" answer.

## Data

- **Source:** [Electronic Components](https://www.kaggle.com/datasets/aryaminus/electronic-components) on Kaggle, by Sunim Acharya
- **Dataset license:** GPL 2
- **Images used:** 1,764 across five classes, after removing 55 exact duplicates, all of them transistors
- **Split:** about 70% training, 15% validation and 15% test, divided separately within each class

| Class | Training | Validation | Test | Total |
| --- | ---: | ---: | ---: | ---: |
| LED | 336 | 72 | 72 | 480 |
| microchip | 323 | 69 | 69 | 461 |
| solenoid | 222 | 48 | 47 | 317 |
| step-down-transformer | 286 | 61 | 61 | 408 |
| transistor | 69 | 15 | 14 | 98 |
| **Total** | **1,236** | **265** | **263** | **1,764** |

The classes are unbalanced: there are about five times as many LED images as transistor images.

Known issues with the data:

- **Near-duplicates:** only byte-for-byte duplicates were removed before splitting. A later check found that 4 test images (2 transistors and 2 step-down transformers) are near-duplicates of training images. Cropped or rotated copies weren't checked for, so there may be more.
- **Wrong label:** at least one LED test image, `led_1_92.jpeg`, shows a cable instead of an LED.
- **Example images:** the 3 examples in the app come from the test set, so they aren't extra evidence of how well the model works.

## How it was trained

Training ran on a GPU in Google Colab, using `notebooks/train.ipynb`.

- **Starting point:** ResNet-18 with ImageNet weights and a new five-class final layer. All layers were fine-tuned.
- **Input:** the whole image resized to 224 × 224 without cropping, which slightly distorts images that aren't square, then normalized with ImageNet's mean and standard deviation.
- **Augmentation (training images only):** random horizontal and vertical flips, rotation up to 20 degrees, and small changes to brightness, contrast, saturation and hue.
- **Loss:** cross-entropy weighted by class, so mistakes on rare classes cost more. Weights ranged from 0.74 for LED to 3.58 for transistor.
- **Settings:** Adam optimizer, learning rate 0.0001, batch size 32, 8 epochs, random seed 42.
- **Model selection:** the weights from epoch 7 were kept because they had the best validation accuracy, 91.3%.

Training accuracy reached 98.5% in epoch 8, while validation accuracy was 89.1%. That gap suggests mild overfitting.

## Performance

Overall test accuracy is **89.4%** (235 of 263 images). The test set was kept separate from training and from choosing the best epoch, but 4 of its images are near-duplicates of training images. Without them, accuracy is 89.2% (231/259) and transistor is 11/12.

| Class | Test accuracy | Correct / test images |
| --- | ---: | ---: |
| LED | 88.9% | 64 / 72 |
| microchip | 91.3% | 63 / 69 |
| solenoid | 91.5% | 43 / 47 |
| step-down-transformer | 85.2% | 52 / 61 |
| transistor | 92.9% | 13 / 14 |

**Transistor had only 14 test images**, so its score is much less reliable than the others. One mistake changes it by about 7 percentage points.

![Test set confusion matrix, with true classes as rows and predicted classes as columns](images/confusion_matrix.png)

## Known failures

On the test set:

- **Step-down transformer called a solenoid:** 8 of 61 images, the most common mistake. The two can look similar.
- **LED called a solenoid:** 5 of 72 images. Similar backgrounds or low-resolution solenoid images may play a part, but neither has been confirmed.

In manual checks of the app, using one photo each:

- **Blurry photo:** a blurry microchip was labelled LED with 90% confidence. Microchip got 10%.
- **Object that isn't a component:** a coin was labelled microchip with 80% confidence, followed by transistor (9%) and solenoid (7%).

As both photos show, **high confidence does not mean the answer is right**.

## What it should not be used for

- **Safety decisions:** don't rely on it to decide whether a part is safe to handle, connect or power.
- **Unchecked decisions:** don't use it to sort, buy, repair or replace parts without a person checking the result.
- **Detecting whether a photo shows a component:** it will name one of the five classes for any image.
- **Other component types:** it can't recognize anything outside its five classes, such as resistors or capacitors.
- **Part details:** it doesn't identify part numbers, ratings, pinouts or faults.
- **Photos with several components:** it gives one set of confidences for the whole image and doesn't locate parts.
