import sys
import zmq
import numpy as np
from PyQt5 import QtWidgets, QtCore
import pyqtgraph as pg

pg.setConfigOption('imageAxisOrder', 'row-major')

class Viewer(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("STXM Live Viewer")
        self.resize(1400, 750)

        ctx = zmq.Context()
        self.md_sock  = ctx.socket(zmq.SUB)
        self.data_sock = ctx.socket(zmq.SUB)
        self.md_sock.connect("tcp://127.0.0.1:50001")
        self.data_sock.connect("tcp://127.0.0.1:50002")
        self.md_sock.setsockopt_string(zmq.SUBSCRIBE, "")
        self.data_sock.setsockopt_string(zmq.SUBSCRIBE, "")

        self.stxm = None
        self.pos = 0
        self.total = 0

        w = QtWidgets.QWidget()
        self.setCentralWidget(w)
        layout = QtWidgets.QVBoxLayout(w)
        hbox = QtWidgets.QHBoxLayout()
        layout.addLayout(hbox)

        # Left: Latest Frame
        left = QtWidgets.QVBoxLayout()
        left.addWidget(QtWidgets.QLabel("<h2>Latest Frame</h2>"), alignment=QtCore.Qt.AlignCenter)
        self.frame_view = pg.ImageView()
        self.frame_view.ui.histogram.hide()
        self.frame_view.ui.roiBtn.hide()
        self.frame_view.ui.menuBtn.hide()
        left.addWidget(self.frame_view)
        self.sum_label = QtWidgets.QLabel("Sum = 0")
        self.sum_label.setStyleSheet("color: cyan; font-size: 20px; font-weight: bold;")
        left.addWidget(self.sum_label, alignment=QtCore.Qt.AlignCenter)
        hbox.addLayout(left)

        # Right: STXM Image
        right = QtWidgets.QVBoxLayout()
        right.addWidget(QtWidgets.QLabel("<h2>Live STXM Image</h2>"), alignment=QtCore.Qt.AlignCenter)
        self.stxm_view = pg.ImageView()
        self.stxm_view.ui.histogram.hide()
        self.stxm_view.ui.roiBtn.hide()
        self.stxm_view.ui.menuBtn.hide()
        right.addWidget(self.stxm_view)
        self.progress = QtWidgets.QLabel("Waiting for STXM Image...")
        self.progress.setStyleSheet("color: red; font-size: 22px; font-weight: bold;")
        right.addWidget(self.progress, alignment=QtCore.Qt.AlignCenter)
        hbox.addLayout(right)

        self.status = QtWidgets.QLabel("Ready")
        self.status.setStyleSheet("background: yellow; color: black; padding: 8px; font-weight: bold;")
        layout.addWidget(self.status)

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.check)
        self.timer.start(5)

    def check(self):
        # Metadata
        while True:
            try:
                md = self.md_sock.recv_json(flags=zmq.NOBLOCK)
                self.new_scan(md)
            except zmq.Again:
                break

        # Frames
        while True:
            try:
                hdr = self.data_sock.recv_json(flags=zmq.NOBLOCK)
                raw = self.data_sock.recv(flags=zmq.NOBLOCK)
                frame = np.frombuffer(raw, dtype=hdr["dtype"]).reshape(hdr["shape"])

                self.frame_view.setImage(frame, autoLevels=False)
                raw_sum = frame.sum()
                self.sum_label.setText(f"Sum = {raw_sum:,.0f}")

                if self.stxm is not None and self.pos < self.total:
                    # image processing
                    signal = raw_sum - frame.size * 0.5
                    value = np.log(max(signal, 10))

                    y = self.pos // self.stxm.shape[1]
                    x = self.pos %  self.stxm.shape[1]
                    if y < self.stxm.shape[0]:
                        self.stxm[y, x] = value
                        self.stxm_view.setImage(self.stxm, autoLevels=True)
                        # autoLevels=True forces contrast update

                    self.pos += 1
                    self.progress.setText(f"Point {self.pos} / {self.total}")

            except zmq.Again:
                break

    def new_scan(self, md):
        nx, ny = md["x_num"], md["y_num"]
        print(f"New scan: {nx}×{ny}")
        self.total = nx * ny
        self.pos = 0
        self.stxm = np.zeros((ny, nx), dtype=np.float64)
        self.stxm_view.setImage(self.stxm, autoLevels=True)
        self.progress.setText("Point 0 / 0")
        self.status.setText(f"SCAN {nx}×{ny} – building image...")

    def closeEvent(self, event):
        self.md_sock.close()
        self.data_sock.close()
        event.accept()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = Viewer()
    win.show()
    sys.exit(app.exec_())