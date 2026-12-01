import numpy as np
import matplotlib.pyplot as plt
import json
import os
from datetime import datetime

def save_measurement(filename, data, sampling_frequency, channels_mask, trigger_level=0.5, trigger_edge=0, note=""):
    """Zapisuje pomiar na stałe do folderu results/"""
    os.makedirs("results", exist_ok=True)
    full_path = os.path.join("results", filename)

    data_list = data.tolist() if hasattr(data, "tolist") else list(data)

    payload = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sampling_frequency": sampling_frequency,
        "channels_mask": channels_mask,
        "trigger_level": trigger_level,
        "trigger_edge": trigger_edge,
        "note": note,
        "num_samples": len(data_list),
        "data": data_list,
    }

    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4)
    print(f"[OK] Zapisano pomiar do pliku: {full_path}")

def load_measurement(filename):
    """Wczytuje pomiar z pliku JSON i zwraca słownik z danymi."""
    with open(filename, "r", encoding="utf-8") as f:
        payload = json.load(f)
    print(f"[OK] Wczytano pomiar z pliku: {filename}")
    return payload


plt.rcParams.update({
    'font.size': 14,          # Baza ogólna
    'axes.titlesize': 16,     # Tytuł wykresu
    'axes.labelsize': 15,     # Podpisy osi (Czas [ms], Napięcie [V])
    'xtick.labelsize': 13,    # Wartości na osi X
    'ytick.labelsize': 13,    # Wartości na osi Y
    'legend.fontsize': 13,    # Legenda
    'figure.titlesize': 18    # Tytuł okna/figury (jeśli używany)
})

def max_freq_test(data, sampling_frequency, channels_mask, trigger_channel=0, trigger_level=1.65):
    if not data:
        print("Brak danych do wyświetlenia.")
        return

    samples = np.array(data, dtype=float)

    active_channels = [ch + 1 for ch in range(3) if (channels_mask >> ch) & 1]
    num_channels = len(active_channels) if len(active_channels) > 0 else 1

    fs_per_channel = sampling_frequency / num_channels
    dt = 1.0 / fs_per_channel

    n_points = samples.shape[0]
    t_ms = np.arange(n_points) * dt * 1e3

    plt.rcParams.update({'font.size': 12})
    fig, ax = plt.subplots(figsize=(11, 6))

    trig_sig = None

    if samples.ndim > 1 and samples.shape[1] > 1:
        for idx, ch_num in enumerate(active_channels):
            ax.plot(t_ms, samples[:, idx], lw=1.5, label=f"Ch{ch_num}")
            if trigger_channel == ch_num:
                trig_sig = samples[:, idx]
    else:
        sig = samples.flatten()
        ch_label = active_channels[0] if active_channels else 1
        ax.plot(t_ms, sig, lw=1.5, label=f"ADC Ch{ch_label}")
        if trigger_channel in (0, ch_label):
            trig_sig = sig

    if trigger_channel > 0 and trig_sig is not None:
        ax.axhline(trigger_level, color="tab:red", linestyle="--", alpha=0.7, 
                   label=f"Trig lvl ({trigger_level:.2f} V)")

        # Ignorujemy pierwsze próbki rozbiegowe
        offset = 5
        sig_cut = trig_sig[offset:]

        # Wykrywamy zbocza rosnące
        rising_idx = np.where((sig_cut[:-1] <= trigger_level) & (sig_cut[1:] > trigger_level))[0] + offset

        t_rising = []
        sample_rising = []

        for idx in rising_idx:
            y0, y1 = trig_sig[idx], trig_sig[idx + 1]
            if y1 != y0:
                frac = (trigger_level - y0) / (y1 - y0)
                idx_exact = idx + frac
                sample_rising.append(idx_exact)
                t_rising.append(idx_exact * dt * 1e3)

        # Zaznaczenie punktów przecięcia
        if t_rising:
            ax.plot(t_rising, [trigger_level] * len(t_rising), 'ro', 
                    markersize=6, zorder=5, label=f"Zbocza rosnące ({len(t_rising)})")

            for t_c in t_rising:
                ax.axvline(t_c, color="tab:red", linestyle=":", alpha=0.6)
                ax.text(t_c, trigger_level + 0.12, f"{t_c:.3f} ms", fontsize=13,
                        rotation=45, verticalalignment="bottom", horizontalalignment="center",
                        color="darkred", fontweight="bold")

        # Rysowanie pomiaru dla każdego kolejnego okresu na samej górze
        # Rysowanie pomiaru dla każdego kolejnego okresu (obniżone, bez częstotliwości)
        # Rysowanie pomiaru dla okresów (kompaktowe, nie wystające poza wykres)
        if len(sample_rising) >= 2:
            base_arrow_y = 1.35  # Tuż nad wierzchołkami fali (max fali to ~1.0 V)

            for i in range(len(sample_rising) - 1):
                t1 = t_rising[i]
                t2 = t_rising[i + 1]
                ds = sample_rising[i + 1] - sample_rising[i]
                dt_p = t2 - t1

                # Naprzemienna wysokość strzałek (1.35 V i 1.75 V), żeby etykiety nie zderzały się w poziomie
                y_pos = base_arrow_y + (i % 2) * 0.40

                # Cienka strzałka wymiarowa
                ax.annotate('', xy=(t1, y_pos), xytext=(t2, y_pos),
                            arrowprops=dict(arrowstyle='<->', color='navy', lw=1.2))

                # Krótki, czytelny podpis wyśrodkowany nad strzałką
                ax.text((t1 + t2) / 2.0, y_pos + 0.05,
                        f"T{i+1}: {ds:.0f} pr. ({dt_p:.3f} ms)",
                        ha='center', va='bottom', fontsize=18, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='navy', alpha=0.85))

                print(f"Okres {i+1} (T{i+1}): {ds:.1f} próbek ({dt_p:.3f} ms)")
            print("------------------------------\n")

    ax.set_title(f"Sygnał z Pico (fs_total = {sampling_frequency/1e3:.1f} kHz, per channel = {fs_per_channel/1e3:.1f} kHz, N = {n_points})", fontsize=13)
    ax.set_xlabel("Czas [ms]", fontsize=13)
    ax.set_ylabel("Napięcie [V]", fontsize=13)
    ax.set_ylim(-0.1, 3.6)  # Lekko podbity limit, żeby zmieścić etykiety u góry
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.show()
    
    
def basic_plot(data, sampling_frequency, channels_mask, trigger_channel=0, trigger_level=1.65):
    if not data:
        print("Brak danych do wyświetlenia.")
        return

    if sampling_frequency > 490_000:
        sampling_frequency = 500_000

    samples = np.array(data, dtype=float)

    active_channels = [ch + 1 for ch in range(3) if (channels_mask >> ch) & 1]
    num_channels = len(active_channels) if len(active_channels) > 0 else 1

    fs_per_channel = sampling_frequency / num_channels
    dt = 1.0 / fs_per_channel

    n_points = samples.shape[0]
    t_ms = np.arange(n_points) * dt * 1e3

    plt.figure(figsize=(10, 5))

    if samples.ndim > 1 and samples.shape[1] > 1:
        for idx, ch_num in enumerate(active_channels):
            plt.plot(t_ms, samples[:, idx], lw=1.5, label=f"Ch{ch_num}")
    else:
        sig = samples.flatten()
        ch_label = active_channels[0] if active_channels else 1
        plt.plot(t_ms, sig, lw=1.5, label=f"ADC Ch{ch_label}")

    if trigger_channel > 0:
        plt.axhline(
            trigger_level,
            color="tab:red",
            linestyle="--",
            alpha=0.7,
            label=f"Trig lvl ({trigger_level:.2f} V)"
        )

    plt.title(
        f"Sygnał z Pico (fs_total = {sampling_frequency/1e3:.1f} kHz, "
        f"per channel = {fs_per_channel/1e3:.1f} kHz, N = {n_points})"
    )
    plt.xlabel("Czas [ms]")
    plt.ylabel("Napięcie [V]")
    plt.ylim(-0.1, 3.5)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.show()