Here is a complete single README file content formatted for GitHub, combining all your STXM Live Viewer project details in one cohesive document:

```markdown
# STXM Live Viewer

A real-time **STXM (Scanning Transmission X-ray Microscopy)** viewer written in Python.  
It visualizes live detector frames and reconstructed STXM images from a ZMQ data stream.

---

## Features

- Live display of detector frames and reconstructed STXM images.
- Supports dynamic scan metadata (grid size, exposure time).
- Simple GUI using PyQt5 and pyqtgraph.
- Export images directly from the GUI.
- Basic image normalization operations (divide, subtract).

---

## Requirements

- Python 3.10+
- PyQt5
- pyqtgraph
- numpy
- pyzmq
- numba (optional, for fast frame generation in emulator)

Install dependencies with:

```
pip install PyQt5 pyqtgraph numpy pyzmq numba
```

---

## Usage

### 1. Publisher Emulator (for testing)

Simulates live STXM data stream with random metadata and frames.

Run it using:

```
python PublisherEmulator.py
```

- Generates scan metadata including `x_num`, `y_num`, `exposure_time_s`.
- Creates random detector frames.
- Sends metadata on `tcp://127.0.0.1:50001`
- Sends frames on `tcp://127.0.0.1:50002`

Supports detector sizes from 200×200 to 4000×4000 pixels.

### 2. Live Viewer

Displays live data using a GUI.

Run it using:

```
python live_viewer.py
```

- Left panel: Live detector frames.
- Right panel: Reconstructed STXM images from frame sums.
- Waits for metadata before updating images; larger grids may take a few frames to appear.
