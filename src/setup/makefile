PYTHON_FILE=main.py
BIN_FILENAME=ESP32_GENERIC_C3-20260406-v1.28.0.bin
# PORT?=/dev/ttyACM0
# BAUD_RATE=460800
BAUD_RATE=115200



.PHONY: default repl connect ls test test-v flash-fw log upload main
default: test



repl:
	uv run mpremote repl

connect:
	uv run mpremote a0

ls:
	uv run mpremote ls

local-deps:
	uv add --editable $(HOME)/projects/http-server/

mount:
	# uv run mpremote mount ../..
	# mpremote mount src/ run src/setup/main.py
	# hecto@SOFI-R90WHCBC:~/projects/mini-server/src/setup$ uv run mpremote mount ../../src/ run ../../src/setup/main.py
	uv run mpremote mount ../../src/ run ../../src/setup/main.py
	# uv run mpremote mount ../../../http-server/

test:
	@ls /dev/ttyACM*
	uv run esptool read-mac

plz-work:
	uv run esptool erase-flash
	uv run esptool --port "/dev/ttyACM0" erase_flash
	uv run esptool --port "/dev/ttyACM0" --chip esp32c3 --baud 1152000 write_flash -z 0x0 $(BIN_FILENAME)

test-v:
	uv run esptool --port /dev/ttyACM0 --baud $(BAUD_RATE) --trace --verbose read-mac

flash-fw:
	@ls /dev/ttyACM*
	uv run esptool erase-flash
	# uv run esptool --port $(PORT)  --baud $(BAUD_RATE) write_flash -z 0x0 $(BIN_FILENAME)
	uv run esptool --port /dev/ttyACM0 --baud $(BAUD_RATE) write-flash -z 0x0 $(BIN_FILENAME)

log:
	@ls /dev/ttyACM*
	uv run rshell --port /dev/ttyACM0

upload-m:
	uv run mpremote cp main.py :main.py

upload-b:
	uv run mpremote cp boot.py :boot.py

main:
	uv run mpremote run main.py
