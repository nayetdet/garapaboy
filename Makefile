.DEFAULT_GOAL := build

.PHONY: setup build install monitor run clean

PORT ?= /dev/ttyACM0
BAUD ?= 921600

setup:
	python3 tools/prepare-retro-go.py

build: setup
	cd build/retro-go && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=playboyzinho build-img launcher retro-core

install: setup
	cd build/retro-go && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=playboyzinho --port=$(PORT) --baud=$(BAUD) install launcher retro-core

run: install
	$(MAKE) monitor

monitor:
	cd build/retro-go/launcher && python3 "$$IDF_PATH/tools/idf_monitor.py" --port=$(PORT) build/launcher.elf

clean:
	cd build/retro-go && python3 rg_tool.py --target=playboyzinho clean launcher retro-core
