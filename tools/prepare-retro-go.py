from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
RETRO_GO = ROOT / "build/retro-go"
PROFILE = ROOT / "firmware/retro-go/playboyzinho"
REVISION = (ROOT / "firmware/retro-go.lock").read_text().strip()


def run(*args):
    subprocess.run(args, check=True)


def replace_source(path, original, replacement):
    contents = path.read_text()
    if replacement in contents:
        return
    if original not in contents:
        raise SystemExit(f"The pinned Retro-Go source changed: {path}")
    path.write_text(contents.replace(original, replacement, 1))


if not (RETRO_GO / ".git").exists():
    RETRO_GO.parent.mkdir(parents=True, exist_ok=True)
    run(
        "git",
        "clone",
        "--filter=blob:none",
        "--no-checkout",
        "https://github.com/ducalex/retro-go.git",
        str(RETRO_GO),
    )

current = subprocess.check_output(
    ["git", "-C", str(RETRO_GO), "rev-parse", "HEAD"], text=True
).strip()
if current != REVISION or not (RETRO_GO / "components/retro-go/config.h").is_file():
    if current != REVISION:
        run("git", "-C", str(RETRO_GO), "fetch", "--depth=1", "origin", REVISION)
    run("git", "-C", str(RETRO_GO), "checkout", "--detach", REVISION)

target = RETRO_GO / "components/retro-go/targets" / PROFILE.name
target.mkdir(parents=True, exist_ok=True)
for name in ("config.h", "env.py", "sdkconfig"):
    (target / name).write_bytes((PROFILE / name).read_bytes())

selector = RETRO_GO / "components/retro-go/config.h"
contents = selector.read_text()
include = f'#include "targets/{PROFILE.name}/config.h"'
if include not in contents:
    marker = "#elif defined(RG_TARGET_ESP32_S3_DEVKIT)\n"
    if marker not in contents:
        raise SystemExit("The pinned Retro-Go target selector has changed.")
    contents = contents.replace(
        marker,
        f"#elif defined(RG_TARGET_{PROFILE.name.upper()})\n{include}\n{marker}",
        1,
    )
    selector.write_text(contents)

launcher = RETRO_GO / "launcher/main"
replace_source(
    launcher / "gui.c",
    ".start_screen = rg_settings_get_number(NS_APP, SETTING_START_SCREEN, START_SCREEN_AUTO),",
    ".start_screen = rg_settings_get_number(NS_APP, SETTING_START_SCREEN, START_SCREEN_BROWSER),",
)
replace_source(
    launcher / "applications.c",
    '''    application("Nintendo Entertainment System", "nes", "nes fc fds nsf zip", "retro-core", 16);
    application("Super Nintendo", "snes", "smc sfc zip", "retro-core", 0);
    application("Nintendo Gameboy", "gb", "gb gbc zip", "retro-core", 0);
    application("Nintendo Gameboy Color", "gbc", "gbc gb zip", "retro-core", 0);''',
    '''    application("Nintendo Gameboy", "gb", "gb gbc zip", "retro-core", 0);
    application("Nintendo Gameboy Color", "gbc", "gbc gb zip", "retro-core", 0);
    application("Nintendo Entertainment System", "nes", "nes fc fds nsf zip", "retro-core", 16);
    application("Super Nintendo", "snes", "smc sfc zip", "retro-core", 0);''',
)
