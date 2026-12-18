"""Pilote MicroPython minimal MCP2515 : CAN standard 11 bits, 125 kbit/s."""
from machine import Pin, SPI
from time import sleep_ms, ticks_ms, ticks_diff


class MCP2515:
    def __init__(self, spi, cs, oscillator_mhz=8):
        self.spi = spi
        self.cs = Pin(cs, Pin.OUT, value=1)
        self._command(0xC0)  # Reset; configuration mode
        sleep_ms(20)
        if self.read(0x0E) & 0xE0 != 0x80:
            raise RuntimeError("MCP2515 inaccessible : verifier SPI, CS et alimentation")
        if oscillator_mhz not in (8, 16):
            raise ValueError("Quartz pris en charge : 8 ou 16 MHz")
        # 125 kbit/s, 16 time quanta.
        self.write(0x2A, 0x01 if oscillator_mhz == 8 else 0x03)
        self.write(0x29, 0xB1)
        self.write(0x28, 0x05)
        self.write(0x60, 0x60)  # RXB0 accepts all valid messages
        self.write(0x70, 0x60)  # RXB1 accepts all valid messages
        self.write(0x2C, 0)
        self.modify(0x0F, 0xE0, 0x00)  # Normal mode
        sleep_ms(10)
        if self.read(0x0E) & 0xE0:
            raise RuntimeError("Impossible de passer le MCP2515 en mode normal")

    def _command(self, command):
        self.cs(0)
        self.spi.write(bytes([command]))
        self.cs(1)

    def read(self, address):
        self.cs(0)
        self.spi.write(bytes([0x03, address]))
        value = self.spi.read(1)[0]
        self.cs(1)
        return value

    def write(self, address, value):
        self.cs(0)
        self.spi.write(bytes([0x02, address, value]))
        self.cs(1)

    def modify(self, address, mask, value):
        self.cs(0)
        self.spi.write(bytes([0x05, address, mask, value]))
        self.cs(1)

    def send(self, identifier, data, timeout_ms=1000):
        if not 0 <= identifier <= 0x7FF or len(data) > 8:
            raise ValueError("Identifiant 11 bits et 8 octets maximum")
        if self.read(0x30) & 0x08:
            raise RuntimeError("Emission precedente encore en cours")
        self.cs(0)
        self.spi.write(bytes([0x02, 0x31, identifier >> 3,
                              (identifier & 7) << 5, 0, 0, len(data)]) + bytes(data))
        self.cs(1)
        self._command(0x81)  # Request to send TXB0
        start = ticks_ms()
        while self.read(0x30) & 0x08:
            if ticks_diff(ticks_ms(), start) >= timeout_ms:
                self.modify(0x30, 0x08, 0)  # Abort this pending transmission
                raise OSError("Pas d'acquittement CAN : verifier l'autre carte et le bus")
            sleep_ms(1)
        if self.read(0x30) & 0x50:
            raise OSError("Erreur d'emission CAN")

    def receive(self):
        flags = self.read(0x2C)
        if flags & 1:
            base, flag = 0x61, 1
        elif flags & 2:
            base, flag = 0x71, 2
        else:
            return None
        self.cs(0)
        self.spi.write(bytes([0x03, base]))
        frame = self.spi.read(13)
        self.cs(1)
        self.modify(0x2C, flag, 0)
        if frame[1] & 0x08 or frame[4] & 0x40:
            return None  # This example handles standard data frames only.
        identifier = (frame[0] << 3) | (frame[1] >> 5)
        return identifier, frame[5:5 + min(frame[4] & 0x0F, 8)]
