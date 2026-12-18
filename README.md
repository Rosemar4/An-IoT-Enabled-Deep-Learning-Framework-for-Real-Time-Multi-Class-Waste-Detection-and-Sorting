# An IoT-Enabled Deep Learning Framework for Real-Time Multi-Class Waste Detection and Automated Sorting



https://github.com/user-attachments/assets/4ef2fa3c-43f9-4b3f-b41e-8dd67b9d91b7



**SORTIFY** · [Paper on OpenReview](https://openreview.net/forum?id=F8ncfZShEg) · [Citation](https://github.com/Rosemar4/IoT-Deep-Learning-Waste-Detection-and-Sorting#citation)

I built SORTIFY to separate bottles, cans, nylon and organic waste. A camera captures each item, YOLOv8n identifies it, and an Arduino controls two servos that tilt the circular tray towards the right compartment.

<!-- Prototype photos -->

## Gazebo simulation

I recreated the same tray and four compartments in Gazebo. One servo tips the tray towards bins 1 and 3. The other handles bins 2 and 4. Gravity carries the item into the bin, then the tray returns to level.

<!-- Gazebo demo -->

From the project folder on Ubuntu 22.04, run the four-bin demo with preset labels.

```bash
bash gazebo/run.sh
```

[Camera mode and setup](gazebo/README.md) · [Original three-class dataset](https://drive.google.com/drive/folders/1KAMCklkbJRYuBIlKmLi7ELV77DJ30og-?usp=sharing)

This is the live demo session
<img width="1414" height="2000" alt="Project finaL" src="https://github.com/user-attachments/assets/93b979e2-e1e7-40c4-8eee-95609d058b42" />
