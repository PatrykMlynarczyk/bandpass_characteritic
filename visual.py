from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt

ACQ_DIR = Path(__file__).resolve().parent / "results"
PERIODS_TO_SHOW = 5

folders = sorted(
    [p for p in ACQ_DIR.iterdir() if p.is_dir()],
    key=lambda p: float(p.name.removesuffix("Hz"))
)

for folder in folders:
    samples = np.load(folder / "samples.npy")
    with open(folder / "params.json", "r", encoding="utf-8") as f:
        params = json.load(f)

    f_sig = float(folder.name.removesuffix("Hz"))
    fs = params["real_sampling_frequency"]
    t = np.arange(len(samples)) / fs

    plt.figure()
    plt.plot(t, samples[:, 0], label="Kanał 1 (col 0)")
    plt.plot(t, samples[:, 1], label="Kanał 2 (col 1)")
    plt.xlim(0, min(t[-1], PERIODS_TO_SHOW / f_sig))
    plt.title(folder.name)
    plt.xlabel("Czas [s]")
    plt.ylabel("Napięcie [V]")
    plt.legend()
    plt.grid(True)

plt.show()