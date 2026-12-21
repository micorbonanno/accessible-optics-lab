"""
Light-to-Tone Sonification System for Accessible Optics Labs
=============================================================
Converts real-time lux readings from an Adafruit TSL2591 sensor into
audible tones, allowing blind and visually impaired students to locate
focal points on an optical bench by ear.

Hardware:  Raspberry Pi 4 · Adafruit TSL2591 (I2C, addr 0x29) · speaker/buzzer
Software:  Python 3, pygame, adafruit-circuitpython-tsl2591

Authors:   Mico Bonanno, Dr. Isinsu Baylam, Dr. Sinem Demirci — Cal Poly San Luis Obispo
License:   MIT
"""

import time
import argparse
from datetime import datetime

import board
import busio
import adafruit_tsl2591
import pygame
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ── sensor setup ─────────────────────────────────────────────────────
def init_sensor(gain="low", integration=100):
    """Initialise TSL2591 on the default I2C bus."""
    GAIN_MAP = {
        "low":  adafruit_tsl2591.GAIN_LOW,   # 1x
        "med":  adafruit_tsl2591.GAIN_MED,   # 25x
        "high": adafruit_tsl2591.GAIN_HIGH,  # 428x
        "max":  adafruit_tsl2591.GAIN_MAX,   # 9876x
    }
    INT_MAP = {
        100: adafruit_tsl2591.INTEGRATIONTIME_100MS,
        200: adafruit_tsl2591.INTEGRATIONTIME_200MS,
        300: adafruit_tsl2591.INTEGRATIONTIME_300MS,
        400: adafruit_tsl2591.INTEGRATIONTIME_400MS,
        500: adafruit_tsl2591.INTEGRATIONTIME_500MS,
        600: adafruit_tsl2591.INTEGRATIONTIME_600MS,
    }
    i2c = busio.I2C(board.SCL, board.SDA)
    sensor = adafruit_tsl2591.TSL2591(i2c)
    sensor.gain = GAIN_MAP[gain]
    sensor.integration_time = INT_MAP[integration]
    return sensor


# ── audio helpers ────────────────────────────────────────────────────
SAMPLE_RATE = 44100

def init_audio():
    pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)

def generate_tone(frequency, duration=0.1):
    """Return a pygame Sound of a pure sine wave."""
    frames = int(duration * SAMPLE_RATE)
    t = np.linspace(0, duration, frames, endpoint=False)
    wave = (np.sin(2 * np.pi * frequency * t) * 32767).astype(np.int16)
    stereo = np.column_stack([wave, wave])
    return pygame.sndarray.make_sound(stereo)

def lux_to_frequency(lux, min_lux=0, max_lux=1000,
                     min_freq=200, max_freq=1200):
    """Linear map from lux range to audible frequency range."""
    lux = max(min_lux, min(max_lux, lux))
    return min_freq + (lux - min_lux) / (max_lux - min_lux) * (max_freq - min_freq)


# ── post-session plot ────────────────────────────────────────────────
def save_plot(lux_readings, filename="intensity_profile.png"):
    """Save a lux-vs-reading-number plot with the peak marked."""
    plt.figure(figsize=(10, 4))
    plt.plot(lux_readings)
    plt.title("Light Intensity Profile Along Bench")
    plt.xlabel("Reading number")
    plt.ylabel("Lux")
    if lux_readings:
        peak_idx = lux_readings.index(max(lux_readings))
        plt.axvline(x=peak_idx, color="r", linestyle="--",
                    label=f"Peak (reading {peak_idx})")
        plt.legend()
    plt.tight_layout()
    plt.savefig(filename)
    print(f"Plot saved as {filename}")


# ── main loop ────────────────────────────────────────────────────────
def run(sensor, max_lux=1000, tone_duration=0.15, loop_delay=0.1):
    timestamps = []
    lux_readings = []
    current_sound = None

    print("Light-to-tone system active.  Press Ctrl+C to stop and view data.")
    print("Move the carriage along the bench. Tone changes with light intensity.\n")

    try:
        while True:
            lux = sensor.lux
            if lux is None:
                lux = 0

            freq = lux_to_frequency(lux, max_lux=max_lux)

            if current_sound:
                current_sound.stop()
            current_sound = generate_tone(freq, duration=tone_duration)
            current_sound.play()

            timestamps.append(datetime.now().isoformat())
            lux_readings.append(lux)
            print(f"Lux: {lux:7.1f}  |  Freq: {freq:6.0f} Hz")

            time.sleep(loop_delay)

    except KeyboardInterrupt:
        print("\n── session ended ──")
        if lux_readings:
            print(f"Readings collected : {len(lux_readings)}")
            print(f"Peak intensity     : {max(lux_readings):.1f} lux")
            save_plot(lux_readings)

    return timestamps, lux_readings


# ── CLI ──────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Light-to-tone sonification for accessible optics labs")
    parser.add_argument("--gain", choices=["low", "med", "high", "max"],
                        default="low", help="TSL2591 gain (default: low / 1x)")
    parser.add_argument("--integration", type=int, default=100,
                        choices=[100, 200, 300, 400, 500, 600],
                        help="Integration time in ms (default: 100)")
    parser.add_argument("--max-lux", type=float, default=1000,
                        help="Lux value mapped to highest tone (default: 1000)")
    args = parser.parse_args()

    sensor = init_sensor(gain=args.gain, integration=args.integration)
    init_audio()
    run(sensor, max_lux=args.max_lux)


if __name__ == "__main__":
    main()
