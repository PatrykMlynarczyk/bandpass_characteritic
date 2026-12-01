from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt

ACQ_DIR = Path(__file__).resolve().parent / "results"

folders = sorted(
    [p for p in ACQ_DIR.iterdir() if p.is_dir()],
    key=lambda p: float(p.name.removesuffix("Hz"))
)

freqs = []
gains_db = []

for folder in folders:
    samples = np.load(folder / "samples.npy")
    f_sig = float(folder.name.removesuffix("Hz"))

    u_in = samples[:, 0] - np.mean(samples[:, 0])
    u_out = samples[:, 1] - np.mean(samples[:, 1])

    upp_in = np.max(samples[:, 0]) - np.min(samples[:, 0])
    upp_out = np.max(samples[:, 1]) - np.min(samples[:, 1])
    
    ku = upp_out / upp_in
    ku_db = 20 * np.log10(ku)

    freqs.append(f_sig)
    gains_db.append(ku)

#plt.ylim(-1, 1)
plt.semilogx(freqs, gains_db, "o-")
plt.title("Charakterystyka amplitudowa")
plt.xlabel("Częstotliwość [Hz]")
plt.ylabel("Wzmocnienie [dB]")
plt.grid(True, which="both")
plt.show()