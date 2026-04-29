import sys
import time
import threading
from collections import deque

import serial
from serial.tools import list_ports

from PyQt5 import QtWidgets, QtCore
import pyqtgraph as pg


# =========================
# Serial Class
# =========================
class SerialPort:
    def __init__(self):
        self.ser = None
        self.rx_buffer = b''

    def list_ports(self):
        ports = list(list_ports.comports())
        return [p.device for p in ports]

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
            except:
                pass
        self.ser = None
        print("Closed")

    def is_open(self):
        return self.ser is not None and self.ser.is_open

    # ===== Send =====
    def send_packet(self, cmd, data: bytes):
        if not self.is_open():
            return
        try:
            packet = bytes([cmd, len(data)]) + data
            self.ser.write(packet)
        except Exception as e:
            print("Send error:", e)
            self.close()

    def set_trigger_mode(self, mode):
        self.send_packet(0x2A, bytes([mode]))

    def set_trigger_level(self, level):
        self.send_packet(0x2B, bytes([level]))

    def set_sample_period(self, period_ns):
        self.send_packet(0x2C, period_ns.to_bytes(4, 'big'))

    # ===== Read =====
    def read_packet(self):
        if not self.is_open():
            time.sleep(0.05)
            return None

        try:
            waiting = self.ser.in_waiting
            if waiting > 0:
                self.rx_buffer += self.ser.read(waiting)
        except Exception as e:
            print("Serial error:", e)
            self.close()
            return None

        start = self.rx_buffer.find(b'\xAA\x55')
        if start == -1:
            if len(self.rx_buffer) > 1024:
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

        checksum = sum(packet[:-1]) & 0xFF
        if checksum != packet[-1]:
            print("Checksum error")
            return None

        return packet[4:-1]


