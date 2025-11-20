# Copilot / AI Agent Instructions

Purpose: quick orientation for AI coding agents working on this small STXM live-viewer emulator project.

- **Big picture**: the repo contains a ZMQ-based data publisher (`emulate_data_stream.py`) and a PyQt/PyQtGraph viewer (`live_viewer.py`). The publisher emits two streams on localhost: metadata (port 50001) as JSON describing a scan (`ScanMD`), and detector frames (port 50002) as a two-part ZMQ message: a small JSON header (`dtype`, `shape`) followed by the raw numpy buffer. The viewer subscribes to both ports, reconstructs frames and builds a summed STXM image (per-scan accumulation).

- **Key files**:
  - `emulate_data_stream.py` — publisher/emulator. Generates `ScanMD` dataclass JSON on 50001 and sends frames on 50002. Uses `numba` for a fast generator (`nb_rand`) but falls back to numpy-only generation.
  - `live_viewer.py` — recommended viewer to run. Connects (SUB) to the same ports and updates two pyqtgraph ImageItems: current detector frame and STXM (sum-of-frame intensity mapped into scan grid).
  - `run.py` — older/alternate viewer that attempts a threaded SUB/Poller approach but contains multiple syntax issues and should NOT be used as canonical without repair. Prefer `live_viewer.py`.
  - `README.md` — contains run example and tested package versions.

- **Messages & data flow (concrete examples)**:
  - Metadata (publisher): `md_pub_sock.send_json(asdict(scan_md))` where `ScanMD` includes keys: `x_num`, `y_num`, `detector_shape`, `exposure_time_s`, etc. Example keys that viewers expect: `x_num`, `y_num`, `detector_shape`.
  - Frame (publisher): first `send_json({"dtype": str(arr.dtype), "shape": arr.shape}, zmq.SNDMORE)`, then `send(arr, copy=False)` (raw bytes). Viewer pattern: `hdr = sock.recv_json(); buf = sock.recv(); arr = np.frombuffer(buf, dtype=hdr['dtype']).reshape(hdr['shape'])`.
  - STXM accumulation (viewer): allocate `stxm = zeros((y_num, x_num))` on metadata receive. Each incoming frame maps to pixel index `i` with `yi = i // x_num`, `xi = i % x_num` and stores pixel intensity `frame.sum()`.

- **Run / dev workflows**:
  - Environment: tested with Python 3.10 (see `README.md`). Minimal packages: `numpy`, `pyzmq`, `pyqtgraph`, `pyqt5` (or other Qt binding supported by pyqtgraph), and `numba` if you want the fast generator in the emulator.
  - To run emulator (publisher): `python emulate_data_stream.py` (starts sending scans to 127.0.0.1:50001/50002).
  - To run viewer: `python live_viewer.py` (connects to publisher ports and displays updates). Start the emulator first to avoid missed initial scan metadata.
  - Suggested pip install (Windows PowerShell):
    ```powershell
    python -m pip install numpy pyzmq pyqtgraph pyqt5 numba
    ```

- **Project-specific conventions & pitfalls**:
  - ZMQ PUB/SUB edge cases: subscribers can miss messages if they connect after the publisher has already sent them. For development, start the publisher first, then the viewer, or add a small sleep in the publisher before sending the first message.
  - dtype consistency: emulator sends `str(data_array.dtype)` (e.g., `'float32'`). Viewer code expects matching dtype strings — ensure both sides agree (live_viewer assumes float32 in practice).
  - Large frames: emulator hints frames up to `4000x4000`. Be mindful of memory usage and GUI responsiveness — pyqtgraph will try to display full arrays; consider downsampling for interactive testing.
  - Use `copy=False` when sending numpy arrays via ZMQ to reduce overhead (already implemented in `emulate_data_stream.py`).

- **Automatic fixes / areas to avoid**:
  - Do not rely on `run.py` as-is — it contains broken syntax and string interpolation errors (e.g., `ftcp{md_host}{md_port}`, missing colons/parentheses). If asked to repair, focus on porting logic from `live_viewer.py` rather than fixing `run.py` line-by-line.

- **Where to look for examples in repo**:
  - Metadata dataclass & generator: `emulate_data_stream.py` (class `ScanMD`, `_generate_md`) — shows scan grid creation and `x_num/y_num` semantics.
  - ZMQ send/receive pattern: `_send_data` in `emulate_data_stream.py` and `read_frame` in `live_viewer.py`.
  - STXM indexing logic: `update()` in `live_viewer.py` (see `current_index` → `yi/xi` math).

If anything here is unclear or you want more detail (e.g., adding a `requirements.txt`, improving `run.py`, or adding tests), tell me which area to expand and I will update this file accordingly.
