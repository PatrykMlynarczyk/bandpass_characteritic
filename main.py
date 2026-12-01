from DAQ import acquire, generate
import numpy as np
from pathlib import Path

sweep_range = [0.5, 1, 2, 3, 3.5, 4, 5, 7, 10, 20, 50, 100, 150, 200, 250, 300, 400, 600, 1000]

path= Path(rf"C:\Users\student\Desktop\characteryzer\results")

params = {
    "sampling_frequency": 25_000,
    "number_of_samples": 100_000,
    "trigger_mode": 0,
    "trigger_channel": 0,
    "trigger_level": 0,
    "channels_mask": 3,
    "trigger_edge": 1
}


for frequency in sweep_range:
    generate(port_number = 10, signal_frequency = frequency) 
    samples, real_fs = acquire(port_number=1, params=params, path = path/(str(frequency)+"Hz"))
    

