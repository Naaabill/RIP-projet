"""Copier ce fichier et mcp2515.py sur chaque Pico, puis executer sur les deux."""
from machine import Pin, SPI
from time import sleep_ms, ticks_ms, ticks_diff
from mcp2515 import MCP2515

# Choisir 1 pour la premiere carte et 2 pour la seconde.
CARTE = 2
# Lire le marquage du quartz du module : 8 ou 16 MHz.
QUARTZ_MHZ = 8
# Adapter ces broches si le cablage est different.
PIN_MISO, PIN_CS, PIN_SCK, PIN_MOSI = 0, 1, 2, 3

spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
          sck=Pin(PIN_SCK), mosi=Pin(PIN_MOSI), miso=Pin(PIN_MISO))
can = MCP2515(spi, PIN_CS, oscillator_mhz=QUARTZ_MHZ)
print("Carte", CARTE, "prete : CAN 125 kbit/s")
last_send = ticks_ms()
while True:
    message = can.receive()
    if message:
        identifier, data = message
        print("Recu ID=0x{:03X} donnees={}".format(identifier, data))
    if ticks_diff(ticks_ms(), last_send) >= 2000:
        last_send = ticks_ms()
        try:
            can.send(0x100 + CARTE, b'Bonjour' + bytes([48 + CARTE]))
            print("Message envoye")
        except OSError as error:
            print("Emission impossible :", error)
    sleep_ms(10)
