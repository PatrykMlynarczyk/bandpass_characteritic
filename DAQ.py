import serial
import time
import numpy as np
import struct
import json
from pathlib import Path

def generate(port_number, signal_frequency):
    ser = serial.Serial(f"COM{port_number}", 115200, timeout=5, write_timeout=2)
    freq = np.float32(signal_frequency).tobytes()
    ser.write(freq)
    ser.flush()
    ser.close()

def acquire(port_number, sampling_frequency, number_of_samples, trigger_mode, 
            trigger_channel=0, trigger_level=1.65, channels_mask=1, trigger_edge=1, path=None):
    
    """
    Packs the acquisition parameters into a binary structure, sends it to the Pico
    microcontroller, then receives and decodes the returned samples.

    Args:
        sampling_frequency: Per-channel sampling frequency Hz().
            Maximum rates per channel:
                1 channel enabled - 500_000
                2 channels enabled - 250_000
                3 channels enabled - 150_000
            
        number_of_samples: Number of samples the Pico will acquire (1 - 100_000).
        
        trigger_channel: Channel used to trigger the acquisition (0 = AUTO, 1-3 = CH1-CH3).
        
        trigger_level: Voltage level that triggers the acquisition, in volts (0 - 3.3).
        
        channels_mask:A decimal-represented bit mask of enabled channels, e.g. 0b101 = 5, enables CH1 and CH3 (1 - 7).
        
        trigger_edge: Edge that starts the acquisition (1 = RISING, 0 = FALLING).

    Returns:
        data: Array of decoded samples in volts.
        
        effective_mask: May differ from the given channels_mask. If the trigger channel
            is not enabled, it is turned on automatically.
            
        t_elapsed: Total transmission time in seconds.
        
        real_frequency: May differ from the requested sampling_frequency. The Pico ADCs
            clock divider has a limited minimum step, so the closest achievable
            frequency is used.
    """
    
    CLOCK_FREQUENCY = 48_000_000
    V_SUPPLY = 3.3
    CONVERTER_RESOLUTION = (2**12 - 1)
    

    
    
    channel_counter = channels_mask.bit_count()
    max_frequency = 500_000 / channel_counter if channel_counter != 3 else 150_000
    
    if (sampling_frequency < 1000) or (sampling_frequency > max_frequency):
        raise ValueError(f"Sampling frequency for {channel_counter} channels must be in range 1000 - {max_frequency}")
    
    if (number_of_samples < 1) or (number_of_samples > 100_000):
        raise ValueError(f"Number of samples must be in range 1 - 100_000")
    
    if (trigger_channel < 0) or (trigger_channel > 3):
        raise ValueError(f"Trigger_channel must be in range 0 - 3")
    
    if (trigger_level < 0) or (trigger_level > 3.3):
        raise ValueError(f"Trigger_level must be in range 1 - 3.3")
    
    if (channels_mask < 1) or (channels_mask > 7):
        raise ValueError(f"Channels_mask must be in range 1 - 7")
    
    if (trigger_edge != 1) and (trigger_edge != 0):
        raise ValueError(f"trigger_edge must 0 or 1")
    
    
    effective_mask = channels_mask
    if trigger_channel > 0:
        effective_mask |= (1 << (trigger_channel - 1))

    trig_raw = int((trigger_level / V_SUPPLY) * CONVERTER_RESOLUTION)
    trig_raw = max(0, min(CONVERTER_RESOLUTION, trig_raw))
    
    clock_divider = int(CLOCK_FREQUENCY / (sampling_frequency*channel_counter))
    real_sampling_frequency = CLOCK_FREQUENCY / (clock_divider * channel_counter)
    
    payload = struct.pack("<IIBBBHB", clock_divider, number_of_samples, effective_mask, trigger_mode, trigger_channel, trig_raw, trigger_edge)
    
    ser = serial.Serial(f"COM{port_number}", 115200, timeout=15)
    ser.write(payload)

    #Recieve
    line = ser.readline()
    line = line.decode("ascii").strip()
    num_channels = bin(effective_mask).count('1')
    
    if not line:
        ser.close()
        return np.empty((0, num_channels), dtype=np.float64), real_sampling_frequency

    raw_samples = np.array([int(line[i:i+3], 16) for i in range(0, len(line), 3)], dtype=np.uint16)
    voltages = raw_samples * (V_SUPPLY / CONVERTER_RESOLUTION)

    samples_per_row = len(voltages) // num_channels
    data = voltages[:samples_per_row * num_channels].reshape(-1, num_channels)
    ser.close()

    
    if path is not None:
        file_path = Path(path)
        folder = file_path.parent
        folder.mkdir(parents=True, exist_ok=True)
        np.save(file_path, data)
    
        params_to_save = {
            "sampling_frequency": sampling_frequency,
            "real_sampling_frequency": real_sampling_frequency,
            "number_of_samples": number_of_samples,
            "trigger_mode": trigger_mode,
            "trigger_channel": trigger_channel,
            "trigger_level": trigger_level,
            "channels_mask": channels_mask,
            "trigger_edge": trigger_edge,
        }
    
        with open(folder / "params.json", "w", encoding="utf-8") as f:
            json.dump(params_to_save, f, indent=4)
    
    return data, real_sampling_frequency