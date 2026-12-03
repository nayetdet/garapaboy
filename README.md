# Playboyzinho

Playboyzinho is a custom firmware for an ESP32-based video game console, handling display, controls, and game execution.

## Getting started

Copy your Game Boy and Game Boy Color game files to a microSD card:

- `roms/gb/` for Game Boy games (`.gb`)
- `roms/gbc/` for Game Boy Color games (`.gbc`)

Insert the card and turn on the console. Use the directional buttons to navigate, A to confirm, and B to go back. Press Start+Select during a game to open the menu.

## Build and install

Install and activate ESP-IDF 5.3.2, connect the console, then run:

```sh
make build
make install PORT=/dev/ttyACM0
```

Replace `/dev/ttyACM0` with the console's serial port if needed. The first build downloads the required files.
