import glob
import json
import re
import numpy as np
import matplotlib.pyplot as plt

with open("params.json", "r", encoding="utf-8") as f:
    p = json.load(f)

fs = p.get("real_sampling_frequency", p["sampling_frequency"])

files = glob.glob("results_*Hz.npy")
files.sort(key=lambda path: float(re.search(r"results_([\d.]+)Hz\.npy", path).group(1)))

fig, axes = plt.subplots(len(files), 1, figsize=(10, 3 * len(files)), squeeze=False)

for ax, path in zip(axes[:, 0], files):
    freq = float(re.search(r"results_([\d.]+)Hz\.npy", path).group(1))
    data = np.load(path)

    if data.size == 0:
        ax.set_title(f"f = {freq:g} Hz (BRAK DANYCH)")
        continue

    samples_to_show = min(len(data), max(50, int(3 * fs / freq)))
    t_ms = np.arange(samples_to_show) / fs * 1000

    for ch in range(data.shape[1]):
        ax.plot(t_ms, data[:samples_to_show, ch], label=f"CH{ch}")

    ax.set_title(f"f = {freq:g} Hz")
    ax.set_xlabel("Czas [ms]")
    ax.set_ylabel("Napięcie [V]")
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right")

plt.tight_layout()
plt.show()