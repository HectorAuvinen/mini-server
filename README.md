# 1

Foo

## Setup

### Initial Setup

- Windows: install usbipd, run as admin

```bash
usbipd list
usbipd bind --busid 1-4 # or whatever port you are using
usbipd attach --wsl --busid 1-4 --auto-attach
```

- WSL: check if device registered by linux
  - `lsusb`
  - `ls /dev/ttyUSB*` (8266)
  - `ls /dev/ttyACM*` (32)

### Environment

```bash
uv init
uv add esptool, mpremote, mip
uv tool install rshell
uv tool install esptool
uv tool install pyserial
# optional:  uv add pyserial
# python -m serial.tools.miniterm /dev/ttyUSB0 115200 (or python -m serial.tools.miniterm /dev/ttyACM0 115200)

```

check device accessibility

```bash

uv run esptool--port /dev/ttyUSB0 read-mac
uv run esptool--port /dev/ttyACM0 read-mac
# optional: uv run python -m serial.tools.miniterm /dev/ttyUSB0 115200 (or python -m serial.tools.miniterm /dev/ttyACM0 115200)
```

Download [micropython](https://micropython.org/download/) binary

Erase flash
esptool erase-flash

Put MCU into flash mode:
unplug -> hold boot -> plug in -> release boot
or
Hold GPIO0 low (connect GPIO0 → GND), press RESET while holding GPIO0 → Release RESET, then release GPIO0.

uv run esptool write-flash -z 0x0 ESP32_GENERIC-20260406-v1.28.0.bin

<!-- esptool write_flash $ESP_BINARY -->

### display

<!-- esptool--port /dev/ttyUSB0 read-mac -->

### 3

mpremote mip install ssd1306
installing micropython libs

uvx mpremote mip install inspect
:~/projects/mini-server$ uvx mpremote mip install github:dhrosa/udataclasses/

#### 4

## TODO

| name             | desc                                         |
| ---------------- | -------------------------------------------- |
| server           | modules: listen loop, base handler, router   |
| display API docs | something like swagger? Call endpoints, etc. |
| peripheral input | call endpoints with e.g. voice?              |
