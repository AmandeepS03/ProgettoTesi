import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, iirnotch

# ----- Parametri -----
fs = 1024          # Frequenza di campionamento
window_size = 256  # finestra RMS in campioni
lowcut = 20        # Hz, passa-alto
highcut = 500      # Hz, passa-basso
notch_freq = 50    # Hz, frequenza del notch per rumore di rete
quality_factor = 30  # Q del filtro notch

# ----- Funzioni filtro -----
def butter_bandpass(lowcut, highcut, fs, order=4):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return b, a

def butter_highpass(cutoff, fs, order=4):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='high')
    return b, a

def notch_filter(data, freq, fs, Q=30):
    b, a = iirnotch(freq / (0.5*fs), Q)
    return filtfilt(b, a, data)

def bandpass_filter(data, lowcut, highcut, fs):
    b, a = butter_bandpass(lowcut, highcut, fs)
    return filtfilt(b, a, data)

def compute_rms(signal, window_size):
    rms = []
    for i in range(len(signal)):
        if i < window_size:
            window = signal[:i+1]
        else:
            window = signal[i-window_size+1:i+1]
        rms.append(np.sqrt(np.mean(np.square(window))))
    return np.array(rms)

# ----- Lettura CSV Shimmer3 -----
file_path = 'Sample.csv'
df = pd.read_csv(file_path, sep="\t", header=0)
df = df[~df['Shimmer9507_Timestamp_Unix_CAL'].str.contains('ms', na=False)]
df.columns = df.columns.str.strip()

# Controlla le colonne
print("Colonne disponibili:", df.columns.tolist())

# Converte le colonne EMG in float
emg_ch1 = df['Shimmer9507_EMG_CH1_16BIT_CAL'].astype(float).values
emg_ch2 = df['Shimmer9507_EMG_CH2_16BIT_CAL'].astype(float).values

# ----- Filtraggio completo -----
def preprocess_emg(signal):
    # 1) Notch 50 Hz
    filtered = notch_filter(signal, notch_freq, fs, quality_factor)
    # 2) Passa-alto 5 Hz per offset DC
    b, a = butter_highpass(5, fs)
    filtered = filtfilt(b, a, filtered)
    # 3) Passa-banda 20-500 Hz
    filtered = bandpass_filter(filtered, lowcut, highcut, fs)
    return filtered

filtered_ch1 = preprocess_emg(emg_ch1)
filtered_ch2 = preprocess_emg(emg_ch2)

# ----- Calcolo RMS -----
rms_ch1 = compute_rms(filtered_ch1, window_size)
rms_ch2 = compute_rms(filtered_ch2, window_size)

# ----- Grafico -----
plt.figure(figsize=(12,6))
plt.plot(rms_ch1, label='EMG CH1 RMS')
plt.plot(rms_ch2, label='EMG CH2 RMS')
plt.xlabel('Campioni')
plt.ylabel('RMS EMG [mV]')
plt.title('Attivazione muscolare posturale')
plt.legend()
plt.show()
