from DAQ import acquire, generate
import numpy as np
from pathlib import Path

sweep_range = [1, 10, 100, 1000]

path= Path(rf"C:\Users\student\Desktop\characteryzer\results")

params = {
    "sampling_frequency": 50_000,
    "number_of_samples": 100_000,
    "trigger_mode": 0,
    "trigger_channel": 0,
    "trigger_level": 0,
    "channels_mask": 4,
    "trigger_edge": 1
}


for frequency in sweep_range:
    generate(port_number = 10, signal_frequency = frequency) 
    samples, real_fs = acquire(port_number=1, params=params, path = path/(str(frequency)+"Hz"))
    

