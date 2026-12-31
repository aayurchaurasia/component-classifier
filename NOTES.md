# Notes

## Data balance
- Most images: LED (480). Fewest: transistor (153). That's about 3.1x.
- Additionally, transistor went from 153 -> 98 images when ommiting duplicates. Since there is now a difference of 5x between the total components we must take bias into account.
- How this could bias the model: The model would be trained on less transistor data so it could mistake some transitors for other compoenets
- Why the transistor test score is less reliable: Since the model gets trained on less data for transistors and honest test of its ability to identify transistors would have a lower score. And with less testing data, each miss is worth more points leading to bigger jumps.