"""Live control of the RFsimulator downlink channel through the UE's telnet server."""
import socket
import time


class Channel:
    def __init__(self, host="127.0.0.1", port=9091, model=0):
        self.model = model
        self.sock = socket.create_connection((host, port), timeout=5)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.sendall(b"\n")
        time.sleep(0.3)
        self._drain()

    def _drain(self):
        out = b""
        self.sock.setblocking(False)
        try:
            while True:
                data = self.sock.recv(65536)
                if not data:
                    break
                out += data
        except BlockingIOError:
            pass
        finally:
            self.sock.settimeout(5)
        return out.decode(errors="replace")

    def set_ploss(self, db):
        """Set the downlink path loss in dB. +1 dB of path loss = -1 dB of SNR (the noise is fixed)."""
        self._drain()
        self.sock.sendall(f"channelmod modify {self.model} ploss {db:.2f}\n".encode())

    def command(self, text, wait=0.3):
        self._drain()
        self.sock.sendall(text.encode() + b"\n")
        time.sleep(wait)
        return self._drain()

    def close(self):
        self.sock.close()
