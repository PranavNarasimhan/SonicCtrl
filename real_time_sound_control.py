import sounddevice as sd
import numpy as np
import pickle
from python_speech_features import mfcc
from keras.models import load_model
from collections import deque, Counter
import time
import subprocess
import pyautogui
import tkinter as tk
from tkinter import ttk
import threading
import pythoncom
import keyboard

# ---------------- CONFIGURATION ----------------
MODEL_PATH = "models/conv.keras"
PICKLE_PATH = "pickles/conv.p"
VIDEO_PATH = # THE ABSOLUTE PATH OF THE VIDEO FILE HAS TO BE PROVIDED HERE
VLC_PATH = # THE ABSOLUTE PATH OF VLC.exe HAS TO BE PROVIDED HERE

LISTEN_DURATION = 5
COOLDOWN_TIME = 5
CHUNK_DURATION = 0.1
SMOOTHING_WINDOW = 10
# ------------------------------------------------

# ---------------- LOAD MODEL ----------------
with open(PICKLE_PATH, "rb") as handle:
    config = pickle.load(handle)
model = load_model(MODEL_PATH)
classes = ["Airplane", "Chainsaw", "Crying baby", "Door knock", "Fireworks", "Snoring"]

RATE = config.rate
CHUNK_SIZE = int(RATE * CHUNK_DURATION)

# ---------------- VLC CONTROL ----------------
def launch_vlc():
    subprocess.Popen([VLC_PATH, VIDEO_PATH])
    time.sleep(3)

def pause_video():
    pyautogui.press('space')

def increase_volume_key():
    for i in range(5):
        keyboard.send("volume up")

# ---------------- AUDIO PREPROCESSING ----------------
def preprocess_audio(audio):
    X = mfcc(audio, RATE,
             numcep=config.nfeat,
             nfilt=config.nfilt,
             nfft=config.nfft)
    X = (X - config.min) / (config.max - config.min + 1e-6)
    X = X.reshape(1, X.shape[0], X.shape[1], 1)
    return X

# ---------------- SOUND CLASSIFICATION ----------------
def listen_and_classify(status_label, listen_button):
    pythoncom.CoInitialize()

    status_label.config(text="🎙 Listening for 5 seconds...", foreground="#00ffff")
    listen_button.config(state="disabled")

    start_time = time.time()
    recent_predictions = deque(maxlen=SMOOTHING_WINDOW)
    smoothed_labels = []

    def callback(indata, frames, time_info, status):
        nonlocal recent_predictions, smoothed_labels
        if status:
            print(status)
        audio = np.squeeze(indata)
        if len(audio) < CHUNK_SIZE:
            return

        X = preprocess_audio(audio)
        y_hat = model.predict(X, verbose=0)
        recent_predictions.append(y_hat)

        avg_pred = np.mean(recent_predictions, axis=0)
        label = classes[np.argmax(avg_pred)]
        smoothed_labels.append(label)

    with sd.InputStream(callback=callback, channels=1, samplerate=RATE, blocksize=CHUNK_SIZE):
        while time.time() - start_time < LISTEN_DURATION:
            time.sleep(0.1)

    if smoothed_labels:
        most_common_label, count = Counter(smoothed_labels).most_common(1)[0]
        status_label.config(text=f"✅ Detected: {most_common_label}", foreground="#00ff88")
        handle_action(most_common_label, status_label)
    else:
        status_label.config(text="⚠️ No sound detected.", foreground="#ff5555")

    status_label.config(text="⏳ Cooldown... wait 5s", foreground="#ffaa00")
    time.sleep(COOLDOWN_TIME)
    listen_button.config(state="normal")
    status_label.config(text="Ready. Click to Listen 🎙", foreground="#ffffff")

# ---------------- ACTION HANDLER ----------------
def handle_action(label, status_label):
    if label in ["Crying baby", "Door knock", "Snoring"]:
        status_label.config(text=f"🛑 {label} detected → Pausing video", foreground="#ff4444")
        pause_video()
        time.sleep(5)
        pause_video()
        status_label.config(text="▶️ Resumed playback", foreground="#00ff88")

    elif label in ["Airplane", "Chainsaw", "Fireworks"]:
        status_label.config(text=f"🔊 {label} detected → Increasing volume by 10%", foreground="#00ffff")
        increase_volume_key()
        time.sleep(1)
        status_label.config(text=f"✅ Volume increased by 1 step (F3)", foreground="#00ff88")

# ---------------- GUI SETUP ----------------
def on_enter(e):
    e.widget.config(style="Hover.TButton")

def on_leave(e):
    e.widget.config(style="TButton")

def start_listening_thread():
    thread = threading.Thread(target=listen_and_classify, args=(status_label, listen_button))
    thread.start()

root = tk.Tk()
root.title("🎧 Real-Time Sound Classification Control")
root.geometry("550x300")
root.configure(bg="#1e1e2f")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")

style.configure("TButton",
                font=("Segoe UI", 12, "bold"),
                foreground="#ffffff",
                background="#3a3a5c",
                padding=10,
                borderwidth=0)
style.map("TButton",
          background=[("active", "#50507a")])

style.configure("Hover.TButton",
                font=("Segoe UI", 12, "bold"),
                foreground="#ffffff",
                background="#50507a",
                padding=10,
                borderwidth=0)

style.configure("Title.TLabel",
                font=("Segoe UI", 18, "bold"),
                foreground="#00ffff",
                background="#1e1e2f")

style.configure("Status.TLabel",
                font=("Segoe UI", 12),
                foreground="#ffffff",
                background="#1e1e2f")

title_label = ttk.Label(root, text="🔊 Sound-Controlled VLC Player", style="Title.TLabel")
title_label.pack(pady=20)

listen_button = ttk.Button(root, text="🎙 Start Listening (5s)", command=start_listening_thread)
listen_button.pack(pady=10)
listen_button.bind("<Enter>", on_enter)
listen_button.bind("<Leave>", on_leave)

status_label = ttk.Label(root, text="Ready. Click to Listen 🎙", style="Status.TLabel")
status_label.pack(pady=20)

glow_frame = tk.Frame(root, bg="#00ffff", height=2)
glow_frame.pack(fill="x", padx=40, pady=(0, 10))

launch_vlc()
root.mainloop()
