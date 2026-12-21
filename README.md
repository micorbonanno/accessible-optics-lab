# Design and Development of Low-Cost Accessible Measurement Tools for Optics Laboratories

Code for an accessibility tool used to translate light intensity readings into audible tones, enabling blind and visually impaired students to locate focal points on an optical bench unassisted. 

Built as part of a physics education research project at Cal Poly San Luis Obispo.

## Hardware

| Component | Purpose |
|---|---|
| Raspberry Pi 4 (1 GB) | Runs the Python script and audio output |
| Adafruit TSL2591 | High-dynamic-range digital light sensor (I2C, addr 0x29) |
| STEMMA QT cable | Solderless connection between Pi and sensor |
| Speaker or piezo buzzer | Audio output (3.5 mm jack or GPIO-driven) |

## Setup

**1. Enable I2C on the Pi**

```bash
sudo raspi-config
# Interface Options → I2C → Enable
```

**2. Install dependencies**

```bash
pip install --break-system-packages -r requirements.txt
```

**3. Verify the sensor is detected**

```bash
sudo i2cdetect -y 1
# Should show device at address 0x29
```

## Usage

```bash
python light_to_tone.py
```

### Options

| Flag | Default | Description |
|---|---|---|
| `--gain` | `low` | Sensor gain: `low` (1×), `med` (25×), `high` (428×), `max` (9876×) |
| `--integration` | `100` | Integration time in ms: 100–600 |
| `--max-lux` | `1000` | Lux value mapped to the highest tone frequency |

**Examples:**

```bash
# Low-light conditions (e.g. dimmed room)
python light_to_tone.py --gain high --max-lux 200

# Bright bench lamp
python light_to_tone.py --gain low --max-lux 2000
```

Press **Ctrl+C** to stop. The script prints the peak lux value and saves `intensity_profile.png` with the peak marked.

## Functionality 

1. The TSL2591 reads lux at ~10 Hz.
2. Each reading is linearly mapped to a frequency (200–1200 Hz by default).
3. A sine-wave tone at that frequency plays through the speaker.
4. As the sensor carriage moves along the optical bench, the tone rises near the focal point and falls away from it.

## Citation

If you use or adapt this system, please cite:

> Bonanno, M., Baylam, I. & Demirci, S. (2027). Design and Development of Low-Cost Accessible Measurement Tools for Optics Laboratories. Proceedings of ETOP 2027.
## License

MIT
