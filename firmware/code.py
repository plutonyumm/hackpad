import time
import board
import digitalio
import busio
import usb_hid
import displayio
import terminalio
import adafruit_displayio_ssd1306

from i2cdisplaybus import I2CDisplayBus
from adafruit_display_text import label
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keycode import Keycode

# start display
displayio.release_displays()

i2c = busio.I2C(board.SCL, board.SDA)
display_bus = I2CDisplayBus(i2c, device_address=0x3C)

display = adafruit_displayio_ssd1306.SSD1306(
    display_bus,
    width=128,
    height=32
)

splash = displayio.Group()
display.root_group = splash

text_area = label.Label(
    terminalio.FONT,
    text="bits:\nready",
    color=0xFFFFFF,
    x=4,
    y=8
)

splash.append(text_area)

# start keyboard output
kbd = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(kbd)

# start switches
def make_button(pin):
    btn = digitalio.DigitalInOut(pin)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    return btn

sw1_zero = make_button(board.D10)
sw2_one = make_button(board.D9)
sw3_back = make_button(board.D8)

bit_buffer = ""

# update display
def update_screen():
    if bit_buffer:
        char_code = int(bit_buffer, 2)
        preview = chr(char_code) if 32 <= char_code <= 126 else "?"
    else:
        preview = "NaChar" # my little twist on NaN

    text_area.text = (
        f"bits: {bit_buffer:<8}\n"
        f"char: {preview} ({len(bit_buffer)}/8)"
    )

update_screen()

# main loop
while True:
    pressed = None

    if not sw1_zero.value:
        bit_buffer += "0"
        pressed = sw1_zero

    elif not sw2_one.value:
        bit_buffer += "1"
        pressed = sw2_one

    elif not sw3_back.value:
        bit_buffer = bit_buffer[:-1]
        pressed = sw3_back

    # debounce
    if pressed is not None:
        update_screen()
        time.sleep(0.02)

        while not pressed.value:
            time.sleep(0.01)

        time.sleep(0.02)

    # 1 byte to go please!
    if len(bit_buffer) == 8:
        ascii_val = int(bit_buffer, 2)

        if ascii_val == 8:
            kbd.send(Keycode.BACKSPACE)

        elif ascii_val == 13:
            kbd.send(Keycode.ENTER)

        elif 32 <= ascii_val <= 126:
            layout.write(chr(ascii_val))

        time.sleep(0.3)
        bit_buffer = ""
        update_screen()

    time.sleep(0.01)

# uhhh none of this code has been tested, but i'll update it properly once i get my stuff!!