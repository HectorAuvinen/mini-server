# PYTHON_FILE=main.py
# BIN_FILENAME=ESP32_GENERIC_C3-20260406-v1.28.0.bin
# BAUD_RATE=115200
#
#
#
# .PHONY: default repl connect ls test test-v flash-fw log upload main
# default: test
#
#
#
# repl:
# 	uv run mpremote repl
#
# connect:
# 	uv run mpremote a0
#
# ls:
# 	uv run mpremote ls
#
# local-deps:
# 	uv add --editable $(HOME)/projects/http-server/
#
#
# test:
# 	@ls /dev/ttyACM*
# 	uv run esptool read-mac
#
#
# flash-fw:
# 	@ls /dev/ttyACM*
# 	uv run esptool erase-flash
# 	# uv run esptool --port $(PORT)  --baud $(BAUD_RATE) write_flash -z 0x0 $(BIN_FILENAME)
# 	# uv run esptool --port /dev/ttyACM0 --baud $(BAUD_RATE) write-flash -z 0x0 $(BIN_FILENAME)
# 	uv run esptool --port "/dev/ttyACM0" --chip esp32c3 --baud 1152000 write_flash -z 0x0 $(BIN_FILENAME)
#
# log:
# 	@ls /dev/ttyACM*
# 	uv run rshell --port /dev/ttyACM0
#
#
# mount:
# 	uv run mpremote mount src/ run src/setup/main.py
#
# 	# uv run mpremote mount ../../src/ run ../../src/setup/main.py
#
PORT ?= auto

FILES = \
	app/main.py \
	app/server.py \
	app/wifi.py \
	secrets.py

# upload:
# 	@for f in $(FILES); do \
# 		mpremote connect $(PORT) fs cp $$f :$$(basename $$f); \
# 	done

upload-p:
	mpremote fs cp peripherals/main.py :main.py
	mpremote fs cp peripherals/bmp180.py :bmp180.py
	mpremote fs cp secrets.py :secrets.py
upload:
	mpremote fs cp app/main.py :main.py
	mpremote fs cp app/wifi.py :wifi.py
	mpremote fs cp app/server.py :server.py
	mpremote fs cp app/display.py :display.py
	mpremote fs cp secrets.py :secrets.py


upload-1:
	mpremote a1 fs cp app/main.py :main.py
	mpremote a1 fs cp app/wifi.py :wifi.py
	mpremote a1 fs cp app/server.py :server.py
	mpremote a1 fs cp app/display.py :display.py
	mpremote a1  fs cp secrets.py :secrets.py
run-1: upload-1
	mpremote a1 reset repl

run-p: upload-p
	mpremote reset repl
run: upload
	mpremote reset repl

repl:
	mpremote connect $(PORT) repl

ls:
	mpremote connect $(PORT) fs ls

clean:
	mpremote connect $(PORT) fs rm main.py
	mpremote connect $(PORT) fs rm server.py
	mpremote connect $(PORT) fs rm wifi.py
	mpremote connect $(PORT) fs rm secrets.py
