from machine import Pin, I2C
from ssd1306 import SSD1306_I2C

i2c = I2C(0, scl=Pin(5), sda=Pin(4))

assert i2c.scan() == [60]

display = SSD1306_I2C(128, 64, i2c)
display.fill(0)
display.text("Hello ESP32", 0, 0)
display.text("Server running", 0, 12)
display.show()
