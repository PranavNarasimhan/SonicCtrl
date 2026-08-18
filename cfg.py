import os
class Config:
    def __init__(self, mode='conv', nfilt=26, nfeat=13, nfft=512, rate=16000):
        self.mode = mode           # 'conv' for CNN, 'time' for RNN/LSTM
        self.nfilt = nfilt         # number of Mel filter banks
        self.nfeat = nfeat         # number of MFCC features
        self.nfft = nfft           # FFT size
        self.rate = rate           # sampling rate
        self.step = int(rate / 10) # step = 0.1 second window
        self.model_path = os.path.join('models', mode + '.keras')
        self.p_path = os.path.join('pickles',mode+'.p')
        