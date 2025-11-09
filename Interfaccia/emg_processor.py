import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # backend non interattivo per server
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, iirnotch
import os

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

def preprocess_emg(signal):
    # 1) Notch 50 Hz
    filtered = notch_filter(signal, notch_freq, fs, quality_factor)
    # 2) Passa-alto 5 Hz per rimuovere l’offset DC
    b, a = butter_highpass(5, fs)
    filtered = filtfilt(b, a, filtered)
    # 3) Passa-banda 20–500 Hz
    filtered = bandpass_filter(filtered, lowcut, highcut, fs)
    return filtered

def process_emg_file(file_path, output_path):
    """
    Processa un file CSV/Excel EMG e genera il grafico salvato come PNG con asse del tempo in minuti precisi.
    """
    try:
        # Lettura file Shimmer3
        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            df = pd.read_excel(file_path, header=0)
        else:
            df = pd.read_csv(file_path, sep="\t", skiprows=1, header=0)

        df.columns = df.columns.str.strip()

        # Rimuove righe con unità di misura (ms, no units, ecc.)
        if len(df) > 0 and isinstance(df.iloc[0, 0], str):
            df = df[~df.iloc[:, 0].astype(str).str.contains('ms|no units', na=False, case=False)]

        df = df.reset_index(drop=True)

        # Trova le colonne
        timestamp_col = [col for col in df.columns if 'Timestamp' in col][0]
        emg_cols = [col for col in df.columns if 'EMG_CH' in col and '16BIT_CAL' in col]

        # Conversione tipi
        timestamps = df[timestamp_col].astype(float).values
        emg_ch1 = df[emg_cols[0]].astype(float).values
        emg_ch2 = df[emg_cols[1]].astype(float).values

        # --- Calcolo tempo reale ---
        t0 = timestamps[0]
        times_sec = (timestamps - t0) / 1000.0  # da ms → s
        total_duration_sec = times_sec[-1] - times_sec[0]
        total_duration_min = total_duration_sec / 60.0
        print(f"Durata del monitoraggio: {total_duration_sec:.2f} s ({total_duration_min:.3f} minuti)")

        # --- Filtraggio e RMS ---
        filtered_ch1 = preprocess_emg(emg_ch1)
        filtered_ch2 = preprocess_emg(emg_ch2)
        rms_ch1 = compute_rms(filtered_ch1, window_size)
        rms_ch2 = compute_rms(filtered_ch2, window_size)

        # Sincronizza asse tempo con RMS
        times_rms = times_sec[:len(rms_ch1)]

        # --- Grafico con durata mostrata sotto al titolo ---
        plt.figure(figsize=(12, 6))
        plt.plot(times_rms / 60, rms_ch1, label='EMG CH1 RMS')
        plt.plot(times_rms / 60, rms_ch2, label='EMG CH2 RMS')
        plt.xlabel('Tempo [minuti]')
        plt.ylabel('RMS EMG [mV]')
        plt.title(f'Durata totale: {total_duration_min:.3f} minuti')
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        return True
    except Exception as e:
        print(f"Errore nel processamento EMG: {e}")
        return False


if __name__ == "__main__":
    os.makedirs("static/graphs", exist_ok=True)
    input_file = r"uploads\SampleEMG_Session1_Shimmer9507_Calibrated_SD (1).csv"
    output_file = r"static\graphs\test.png"

    if process_emg_file(input_file, output_file):
        print(f"Grafico salvato con successo in: {output_file}")
    else:
        print("Errore durante il processamento del file")
