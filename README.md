# SonicCtrl-A-Deep-Learning-Pipeline-For-Real-Time-Media-Playback
SonicCtrl is an AI pipeline for real-time media control via environmental sound classification. Featuring an optimized 10-layer CNN trained on the ESC-50 dataset using MFCC embeddings, it achieves 95.77% accuracy with under 300ms latency. It seamlessly integrates with the VLC Python API for hands-free automation.

# Dataset:
https://www.kaggle.com/datasets/mmoreaux/environmental-sound-classification-50

# Steps To Run:

1. Organizing the folder structure as such is necessary.

2. We should install the necessary packages with the command "python -r requirements.txt".

3. The "cfg.py" has to be run before the eda.ipynb.

4. The model is already loaded in the eda.ipynb. If any changes are needed to the model, it can be done in this eda.py file. It can be re-run by running each cell of the jupyter file. The dataset_path in eda.py file has to be provided with the path of "Necessary labels" folder.

5. The real-time implementation code is loaded in the real_time_sound_control where the media's path has to be provided in the label VIDEO_PATH. Also, the VLC_PATH has to be provided with the actual VLC Media Player's .exe file location in the system. This can be found by "Right clicking on VLC-->Open File Location-->Copying the path and pasting it to the variable VLC_PATH". The file can be run by "python real_time_sound_control.py"

6. The optimal number of epochs during training is 12 for the existing learning rate.

7. There are certain parts in the code where location segment of certain folder/file have been provided with instructions to add the right path there.

ORDER TO RUN: cfg.py file-->All cells of eda.py(OPTIONAL BECAUSE MODEL IS ALREADY BUILT AND SAVED)-->real_time_sound_control.py
