.DEFAULT_GOAL := build

PORT ?= /dev/ttyACM0
BAUD ?= 921600

.PHONY: prepare build flash monitor run clean

prepare:
	python3 tools/prepare-retro-go.py

build: prepare
	cd build/retro-go && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=playboyzinho build-img launcher retro-core

flash: prepare
	cd build/retro-go && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=playboyzinho --port=$(PORT) --baud=$(BAUD) install launcher retro-core

monitor:
	cd build/retro-go/launcher && python3 "$$IDF_PATH/tools/idf_monitor.py" --port=$(PORT) build/launcher.elf

run: flash
	$(MAKE) monitor

clean:
	cd build/retro-go && python3 rg_tool.py --target=playboyzinho clean launcher retro-core
