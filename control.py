import api
import plotting
import serial

# Default configuration parameters
sampling_frequency = 100000
number_of_samples = 1000
trigger_mode = 0
trigger_channel = 3
trigger_level = 1.65
trigger_edge = 1  
channels_mask = 0b001
port = "COM1"
rec = serial.Serial(port, 115200, timeout=5)

print("Oscilloscope CLI ready.")
print("Commands: fs, n, trigger, level, edge, channels, show, start, exit")

while True:
    try:
        raw_input_line = input("scope> ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        break

    if not raw_input_line:
        continue

    parts = raw_input_line.split()
    keyword = parts[0].lower()
    value = parts[1] if len(parts) > 1 else None

    if keyword == "fs":
        if value:
            sampling_frequency = int(value)
            print(f"Sampling frequency: {sampling_frequency} Hz")
        else:
            print("Specify a value, example: fs 100000")

    elif keyword == "n":
        if value:
            number_of_samples = int(value)
            print(f"Number of samples: {number_of_samples}")
        else:
            print("Specify a value, example: n 1000")
            
    elif keyword == "mode":
        if value:
            trigger_mode = int(value)
            print(f"Trigger mode: {trigger_edge}")
        else:
            print("Specify valid mode: 0 for auto or 1 for trigger")

    elif keyword == "trigger":
        if value:
            trigger_channel = int(value)
            print(f"Trigger channel: CH{trigger_channel}")
        else:
            print("Specify a channel, example: channel 1 or choose AUTO")

    elif keyword == "level":
        if value:
            trigger_level = float(value)
            print(f"Trigger level: {trigger_level:.2f} V")
        else:
            print("Specify a voltage level, example: level 1.65")

    elif keyword == "edge":
        if value:
            trigger_edge = int(value)
            print(f"Trigger edge: {trigger_edge}")
        else:
            print("Specify valid edge: edge 0 or edge 1")
            
    elif keyword == "channels":
        if value and len(value) <= 3 and set(value).issubset({"0", "1"}):
            channels_mask = int(value[::-1], 2)
            print(f"Channels enabled: {channels_mask:03b}")
        else:
            print("Use up to 3 bits (CH1..CH3), example: channels 101 (CH1 and CH3)")

    elif keyword == "show":
        print("-" * 50)
        print(f"Sampling Frequency : {sampling_frequency} Hz")
        print(f"Number of Samples  : {number_of_samples}")
        print(f"Trigger mode    : {trigger_mode}")
        com = "AUTO" if trigger_channel == "auto" else f"CH{trigger_channel}"
        print(f"Trigger Channel    :", com)
        print(f"Trigger Level      : {trigger_level:.2f} V")
        print(f"Trigger Edge       : {trigger_edge}")
        active_channels = [ch + 1 for ch in range(3) if (channels_mask >> ch) & 1]
        print(f"Active Channels    : {active_channels}")
        print("-" * 50)

    elif keyword == "start":
        
        print("Acquiring data...")
        data, used_mask, t_elapsed, real_frequency = api.acquire(
            port = rec,
            sampling_frequency=sampling_frequency,
            number_of_samples=number_of_samples,
            trigger_mode = trigger_mode,
            trigger_channel=trigger_channel,
            trigger_level=trigger_level,
            channels_mask=channels_mask,
            trigger_edge=trigger_edge
        )
        plotting.basic_plot(data, real_frequency, used_mask, trigger_channel, trigger_level)
    elif keyword == "exit":
        print("Exiting.")
        break

    else:
        print(f"Unknown command: '{keyword}'. Type 'show' or a valid command parameter.")