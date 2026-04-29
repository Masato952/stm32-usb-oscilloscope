# STM32 USB Oscilloscope (WIP)

## Demo

### Sine (10 kHz)

![sine](doc/png/sine_10khz.png)

### Square (1 kHz)

![square](doc/png/square_1khz.png)

### Triangle (100 Hz)

![triangle](doc/png/triangle_100hz.png)

---

## Overview

A simple oscilloscope built with STM32 and a Python GUI.

* Timer-triggered ADC sampling
* DMA circular buffer
* USB CDC data transfer
* Real-time waveform display (PyQtGraph)

---

## Features

* Continuous sampling (8-bit, DMA circular)
* AUTO mode (free-running display)
* Adjustable sampling rate: **5 kSPS – 500 kSPS**
* USB frame transmission (2048 samples/frame)
* Real-time plotting with time axis scaling

---

## Data Format

```
[0xAA][0x55][LEN_H][LEN_L][DATA...][CHECKSUM]
```

---

## Project Structure

```
Core/      → STM32 firmware  
Python/    → PC oscilloscope UI  
doc/png/   → screenshots  
```

---

## Status

* ✅ Basic acquisition and display working
* ⚠️ Trigger system not implemented yet
* ⚠️ No voltage scaling

---

## TODO

* Trigger modes (NORMAL / SINGLE)
* Pre/Post trigger buffer
* Volt/Div & Time/Div controls
* Larger buffer depth

---

## Notes

This version focuses on **real-time streaming**.
Future updates will move toward a more complete oscilloscope design.

---
