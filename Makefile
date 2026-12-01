.DEFAULT_GOAL := build

RETRO_GO_DIR ?= build/retro-go
TARGET ?= playboyzinho
PORT ?= /dev/ttyACM0
BAUD ?= 921600
APPS ?= launcher retro-core

.PHONY: prepare build flash monitor run clean

prepare:
	python3 tools/prepare-retro-go.py

build: prepare
	@if [ -z "$$IDF_PATH" ]; then echo "Set IDF_PATH and source its export.sh before building." >&2; exit 1; fi
	cd $(RETRO_GO_DIR) && . "$$IDF_PATH/export.sh" >/dev/null && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=$(TARGET) build-img $(APPS)

flash: prepare
	@if [ -z "$$IDF_PATH" ]; then echo "Set IDF_PATH and source its export.sh before flashing." >&2; exit 1; fi
	cd $(RETRO_GO_DIR) && . "$$IDF_PATH/export.sh" >/dev/null && PROJECT_NAME=playboyzinho python3 rg_tool.py --target=$(TARGET) --port=$(PORT) --baud=$(BAUD) install $(APPS)

monitor: prepare
	@if [ -z "$$IDF_PATH" ]; then echo "Set IDF_PATH and source its export.sh before monitoring." >&2; exit 1; fi
	cd $(RETRO_GO_DIR)/launcher && . "$$IDF_PATH/export.sh" >/dev/null && python3 "$$IDF_PATH/tools/idf_monitor.py" --port=$(PORT) build/launcher.elf

run:
	$(MAKE) flash PORT=$(PORT) BAUD=$(BAUD)
	$(MAKE) monitor PORT=$(PORT)

clean: prepare
	@if [ -z "$$IDF_PATH" ]; then echo "Set IDF_PATH and source its export.sh before cleaning." >&2; exit 1; fi
	cd $(RETRO_GO_DIR) && . "$$IDF_PATH/export.sh" >/dev/null && python3 rg_tool.py --target=$(TARGET) clean $(APPS)
