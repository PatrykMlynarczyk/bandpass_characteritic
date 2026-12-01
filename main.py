from api import acquire
import json
import numpy as np
import serial
import time

recieverPort = 'COM1'
generatorPort = 'COM10'

rec = serial.Serial(recieverPort, 115200, timeout=15)
gen = serial.Serial(generatorPort, 115200, timeout=5)
time.sleep(2)

sweep_range = [1, 10, 100, 1000]

params = {
    "sampling_frequency": 50_000,
    "number_of_samples": 100_000,
    "trigger_mode": 0,
    "trigger_channel": 0,
    "trigger_level": 0,
    "channels_mask": 4,
    "trigger_edge": 1
}

with open("params.json", "w", encoding="utf-8") as jf:
    json.dump(params, jf, indent=4)

for i in sweep_range:
    print(i)
    gen.write(f"{i}\n".encode('utf-8'))
    gen.flush()
    time.sleep(1)
    rec.reset_input_buffer()

    samples, real_fs = acquire(port=rec, **params)
    if i == sweep_range[0]:
        with open("params.json", "w", encoding="utf-8") as jf:
            json.dump({**params, "real_sampling_frequency": real_fs}, jf, indent=4)
    print("done")
    np.save(f"results_{i}Hz.npy", samples)

rec.close()
gen.close()