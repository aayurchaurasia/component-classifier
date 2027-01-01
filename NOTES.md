# Notes

## Data balance
- Most images: LED (480). Fewest: transistor (153). That's about 3.1x.
- Additionally, transistor went from 153 -> 98 images when omitting duplicates. Since there is now a difference of 5x between the total components we must take bias into account.
- How this could bias the model: The model would be trained on less transistor data so it could mistake some transistors for other components
- Why the transistor test score is less reliable: Since the model gets trained on less data for transistors an honest test of its ability to identify transistors would have a lower score. And with less testing data, each miss is worth more points leading to bigger jumps.

## Data augmentation
- Random flips: Flipping the images left to right or up and down so that regardless of the way a component is facing the model can still identify it
- Random rotations: Rotating the images by some angle, since components can be in any rotation or angle it's important for the model to learn that
- Color jitter: Changing the brightness of the image, so that regardless of lighting, darkness or bright or somewhere in between the model can identify
- Why only training images are augmented: Train the model from variations of each image so that it can learn a pattern to apply for the val and test images

## Results
- Epochs trained: 8 (best was epoch 7)
- Training curves: training reached 98.5%. Validation stayed around 88-91%
  after epoch 2, peaking at 91% in epoch 7, so there is mild overfitting
- Overall test accuracy: 89.4% (235/263)
- Per class: LED 88.9%, microchip 91.3%, solenoid 91.5%,
  step-down-transformer 85.2%, transistor 92.9% (only 14 images)
- Most confused: transformer called solenoid (8), LED called solenoid (5)
- Why I think that happened: Solenoids and transformers can look similar, LEDs could have had similar surroundings in some images with the solenoids. One possible issue is that the solenoid images were low resolution, this could contribute to misses.
- What I would try next: Add in more unique pictures for each of them, as well as various backgrounds so that the model doesn't memorize the surroundings.

## App testing
- Normal photo: Normal LED -> 100%
- Blurry photo: Top guesses for a blurry microchip image --> 90% LED, 10% Microchip
- Odd angle: Top guess for odd angle of transistor (upside down) --> 99% transistor, 1% microchip
- Coin (not a component): 80% microchip, 9% transistor, 7% solenoid 
- What I learned: Without ample data and examples, training a model will result in error for odd images. So to account for that, the images a model gets trained on should include odd types, non types, and obvious types 