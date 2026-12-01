# Playboyzinho

Firmware for the ESP32-S3 N16R8 handheld board in this repository. It uses Retro-Go for Game Boy and Game Boy Color emulation, the 320×240 ILI9341 display, the separate SPI microSD slot, and the MAX98357A I2S amplifier.

The firmware source is pinned to [ducalex/retro-go](https://github.com/ducalex/retro-go) at the revision recorded in `firmware/retro-go.lock`.

## Build and flash

Install ESP-IDF 5.3.2, set `IDF_PATH` to that checkout, and activate its environment:

```sh
export IDF_PATH=/path/to/esp-idf-v5.3.2
source "$IDF_PATH/export.sh"
make build
make flash PORT=/dev/ttyACM0
make monitor PORT=/dev/ttyACM0
```

The first build downloads the pinned Retro-Go revision into the ignored `build/retro-go` directory and applies the Playboyzinho target profile. `make flash` builds and writes the complete launcher and emulator image. `make run` flashes the image and opens the serial monitor.

## Game files

Format the microSD card as FAT32. Place legally obtained Game Boy ROMs in `roms/gb/` and Game Boy Color ROMs in `roms/gbc/` at the card root. Supported files use `.gb` and `.gbc` extensions. On a fresh setup, the launcher opens directly to the Game Boy library; use Start to move to Game Boy Color. ROM names are sorted, and cover previews load from `romart/gb/` and `romart/gbc/` when available.

The in-game menu shortcut is Start+Select. The board's SW10 switch enables the MAX98357A amplifier; the audio output uses the I2S pins in the schematic.

## Button mapping

| Control | Button | GPIO |
|---|---:|---:|
| Up | SW6 | 38 |
| Right | SW5 | 40 |
| Down | SW8 | 47 |
| Left | SW7 | 21 |
| A | SW1 | 2 |
| B | SW2 | 42 |
| Start | SW3 | 41 |
| Select | SW4 | 39 |

All buttons are active low with internal pull-ups.
