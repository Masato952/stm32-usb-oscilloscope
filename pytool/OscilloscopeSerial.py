import sys
import time
import threading
from collections import deque
import math
import numpy as np

import serial
from serial.tools import list_ports

from PyQt5 import QtWidgets, QtCore
import pyqtgraph as pg


# =========================
# 串口类
# =========================
class SerialPort:
    def __init__(self):
        self.ser = None
        self.rx_buffer = b''

    @staticmethod
    def list_ports():
        return [p.device for p in list_ports.comports()]

    def open(self, port, baud=115200):
        try:
            self.ser = serial.Serial(port, baudrate=baud, timeout=0.05)
            self.rx_buffer = b''
            print(f"Connected: {port}")
            return True
        except Exception as e:
            print("Open failed:", e)
            return False

    def close(self):
        if self.ser:
            try:
                self.ser.close()
                print("Closed")
            except:
                pass
        self.ser = None

    def is_open(self):
        return self.ser is not None and self.ser.is_open

    def send_packet(self, cmd, data: bytes):
        if not self.is_open():
            return

        LENGTH_BASE = 0x24
        length = LENGTH_BASE + len(data)

        packet = bytearray()
        packet.append(0x5B)
        packet.append(length)
        packet.append(cmd)
        packet.extend(data)
        packet.append(0x5D)

        self.ser.write(packet)

    def read_packet(self):
        if not self.is_open():
            return None

        try:
            if self.ser.in_waiting:
                self.rx_buffer += self.ser.read(self.ser.in_waiting)
        except:
            self.close()
            return None

        start = self.rx_buffer.find(b'\xAA\x55')
        if start == -1:
            if len(self.rx_buffer) > 4096:
                self.rx_buffer = self.rx_buffer[-4:]
            return None

        if len(self.rx_buffer) < start + 4:
            return None

        length = (self.rx_buffer[start+2] << 8) | self.rx_buffer[start+3]
        total_len = 4 + length + 1

        if len(self.rx_buffer) < start + total_len:
            return None

        packet = self.rx_buffer[start:start+total_len]
        self.rx_buffer = self.rx_buffer[start+total_len:]

        if (sum(packet[:-1]) & 0xFF) != packet[-1]:
            return None

        return packet[4:-1]


# =========================
# UI
# =========================
class OscilloscopeUI(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Serial Oscilloscope")
        self.resize(1200, 700)

        self.serial = SerialPort()
        self.running = True

        self.plot_buf = deque(maxlen=20000)
        self.lock = threading.Lock()

        self.last_sample_send = 0
        self.current_fs = 100000  # 默认采样率

        # ===== UI =====
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QHBoxLayout(central)

        self.plot = pg.PlotWidget()
        self.plot.showGrid(x=True, y=True)
        self.plot.setLabel('bottom', 'Time', units='s')
        self.curve = self.plot.plot(pen='y')
        layout.addWidget(self.plot, 3)

        # ===== 控制区 =====
        control = QtWidgets.QVBoxLayout()

        self.label_status = QtWidgets.QLabel("● Disconnected")
        self.label_status.setStyleSheet("color: gray; font-size:16px;")
        control.addWidget(self.label_status)

        self.combo_port = QtWidgets.QComboBox()
        control.addWidget(self.combo_port)

        self.btn_refresh = QtWidgets.QPushButton("Refresh")
        control.addWidget(self.btn_refresh)

        self.btn_connect = QtWidgets.QPushButton("Connect")
        control.addWidget(self.btn_connect)

        self.btn_disconnect = QtWidgets.QPushButton("Disconnect")
        control.addWidget(self.btn_disconnect)

        self.btn_run = QtWidgets.QPushButton("RUN")
        self.btn_run.setCheckable(True)
        self.btn_run.setChecked(True)
        control.addWidget(self.btn_run)

        self.btn_clear = QtWidgets.QPushButton("CLEAR")
        control.addWidget(self.btn_clear)

        control.addWidget(QtWidgets.QLabel("Mode"))
        self.trigger_mode = QtWidgets.QComboBox()
        self.trigger_mode.addItems(["AUTO", "NORMAL", "SINGLE", "STOP"])
        control.addWidget(self.trigger_mode)

        control.addWidget(QtWidgets.QLabel("Trig Level"))
        self.slider_trig = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_trig.setRange(0, 255)
        control.addWidget(self.slider_trig)

        # ===== 采样率 =====
        control.addWidget(QtWidgets.QLabel("Sample Rate"))

        self.label_sample = QtWidgets.QLabel("Sampling: ---")
        control.addWidget(self.label_sample)

        self.label_time_div = QtWidgets.QLabel("Time/Div: ---")
        control.addWidget(self.label_time_div)

        self.slider_sample = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_sample.setRange(0, 100)
        self.slider_sample.setValue(80)
        control.addWidget(self.slider_sample)

        control.addStretch()
        layout.addLayout(control, 1)

        # ===== 事件 =====
        self.btn_refresh.clicked.connect(self.refresh_ports)
        self.btn_connect.clicked.connect(self.connect_serial)
        self.btn_disconnect.clicked.connect(self.disconnect_serial)

        self.trigger_mode.currentIndexChanged.connect(self.on_mode)
        self.slider_trig.sliderReleased.connect(self.on_trig)
        self.slider_sample.valueChanged.connect(self.on_sample)

        self.btn_clear.clicked.connect(self.clear_plot)

        # ===== 定时器 =====
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(30)

        self.refresh_ports()
        threading.Thread(target=self.reader_thread, daemon=True).start()

    # =========================
    def slider_to_fs(self, val):
        f_min = 5_000
        f_max = 500_000
        ratio = val / 100.0
        return int(f_min * (f_max / f_min) ** ratio)

    # =========================
    def refresh_ports(self):
        self.combo_port.clear()
        self.combo_port.addItems(self.serial.list_ports())

    def connect_serial(self):
        port = self.combo_port.currentText()
        if self.serial.open(port):
            self.set_connected_ui(True)

    def disconnect_serial(self):
        self.serial.close()
        self.set_connected_ui(False)

    def set_connected_ui(self, ok):
        if ok:
            self.label_status.setText("● Connected")
            self.label_status.setStyleSheet("color: green; font-size:16px;")
        else:
            self.label_status.setText("● Disconnected")
            self.label_status.setStyleSheet("color: gray; font-size:16px;")

    # =========================
    def reader_thread(self):
        while self.running:
            if not self.serial.is_open():
                time.sleep(0.1)
                continue

            data = self.serial.read_packet()
            if data:
                with self.lock:
                    self.plot_buf.extend(data)
                    if len(self.plot_buf) > 20000:
                        for _ in range(5000):
                            self.plot_buf.popleft()

    # =========================
    def on_mode(self, index):
        self.serial.send_packet(0x2A, bytes([index]))

    def on_trig(self):
        self.serial.send_packet(0x2B, bytes([self.slider_trig.value()]))

    def on_sample(self):
        now = time.time()
        if now - self.last_sample_send < 0.05:
            return
        self.last_sample_send = now

        fs = self.slider_to_fs(self.slider_sample.value())
        self.current_fs = fs

        self.serial.send_packet(0x2D, fs.to_bytes(4, 'big'))

        if fs >= 1000:
            text = f"{fs/1000:.1f} kSPS"
        else:
            text = f"{fs} SPS"

        self.label_sample.setText(f"Sampling: {text}")

    # =========================
    def clear_plot(self):
        with self.lock:
            self.plot_buf.clear()

    def update_plot(self):
        if not self.btn_run.isChecked():
            return

        with self.lock:
            if not self.plot_buf:
                return
            y = list(self.plot_buf)

        # ===== 时间轴 =====
        dt = 1.0 / self.current_fs
        max_t = len(y) * dt

        if max_t < 1e-3:
            scale = 1e6
            unit = "μs"
        elif max_t < 1:
            scale = 1e3
            unit = "ms"
        else:
            scale = 1
            unit = "s"

        x = np.arange(len(y)) * dt * scale

        self.curve.setData(x, y)
        self.plot.setLabel('bottom', f"Time ({unit})")
        self.plot.setYRange(0, 255)

        # ===== Time/Div =====
        divisions = 10
        time_per_div = max_t / divisions

        if time_per_div < 1e-6:
            val = time_per_div * 1e6
            unit = "μs"
        elif time_per_div < 1e-3:
            val = time_per_div * 1e3
            unit = "ms"
        else:
            val = time_per_div
            unit = "s"

        self.label_time_div.setText(f"Time/Div: {val:.2f} {unit}")

    # =========================
    def closeEvent(self, event):
        self.running = False
        self.serial.close()
        event.accept()


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = OscilloscopeUI()
    win.show()
    sys.exit(app.exec_())