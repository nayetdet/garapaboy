from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
RETRO_GO = ROOT / "build" / "retro-go"
TARGET_NAME = "playboyzinho"
TARGET_SOURCE = ROOT / "firmware" / "retro-go" / TARGET_NAME
LOCK_FILE = ROOT / "firmware" / "retro-go.lock"
REPOSITORY = "https://github.com/ducalex/retro-go.git"
COMMIT = LOCK_FILE.read_text().strip()


def run(*args):
    subprocess.run(args, check=True)


if not (RETRO_GO / ".git").exists():
    RETRO_GO.parent.mkdir(parents=True, exist_ok=True)
    run("git", "clone", "--filter=blob:none", "--no-checkout", REPOSITORY, str(RETRO_GO))

current = subprocess.check_output(
    ["git", "-C", str(RETRO_GO), "rev-parse", "HEAD"], text=True
).strip()
if current != COMMIT or not (RETRO_GO / "components" / "retro-go" / "config.h").is_file():
    if current != COMMIT:
        run("git", "-C", str(RETRO_GO), "fetch", "--depth=1", "origin", COMMIT)
    run("git", "-C", str(RETRO_GO), "checkout", "--detach", COMMIT)

target = RETRO_GO / "components" / "retro-go" / "targets" / TARGET_NAME
target.mkdir(parents=True, exist_ok=True)
for name in ("config.h", "env.py", "sdkconfig"):
    (target / name).write_bytes((TARGET_SOURCE / name).read_bytes())

selector = RETRO_GO / "components" / "retro-go" / "config.h"
contents = selector.read_text()
include = '#include "targets/playboyzinho/config.h"'
if include not in contents:
    marker = "#elif defined(RG_TARGET_ESP32_S3_DEVKIT)\n"
    if marker not in contents:
        raise SystemExit("The pinned Retro-Go target selector has changed.")
    contents = contents.replace(
        marker,
        '#elif defined(RG_TARGET_PLAYBOYZINHO)\n'
        + include
        + "\n"
        + marker,
        1,
    )
    selector.write_text(contents)
