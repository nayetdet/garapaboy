from __future__ import annotations

from pathlib import Path
import subprocess


ROOT: Path = Path(__file__).resolve().parents[1]
RETRO_GO_DIR: Path = ROOT / "build/retro-go"
TARGET_PROFILE: Path = ROOT / "firmware/retro-go/playboyzinho"
PINNED_REVISION: str = (ROOT / "firmware/retro-go.lock").read_text().strip()


def run_git(*args: str) -> None:
    subprocess.run(("git", "-C", str(RETRO_GO_DIR), *args), check=True)


def apply_source_change(path: Path, old_text: str, new_text: str) -> None:
    contents = path.read_text()
    if new_text in contents:
        return

    if old_text not in contents:
        raise SystemExit(f"The pinned Retro-Go source changed: {path}")

    path.write_text(contents.replace(old_text, new_text, 1))


def main() -> None:
    if not (RETRO_GO_DIR / ".git").exists():
        RETRO_GO_DIR.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            (
                "git", "clone", "--filter=blob:none", "--no-checkout",
                "https://github.com/ducalex/retro-go.git", str(RETRO_GO_DIR),
            ),
            check=True,
        )

    current_revision: str = subprocess.check_output(
        ("git", "-C", str(RETRO_GO_DIR), "rev-parse", "HEAD"), text=True
    ).strip()

    target_selector: Path = RETRO_GO_DIR / "components/retro-go/config.h"
    if current_revision != PINNED_REVISION or not target_selector.is_file():
        if current_revision != PINNED_REVISION:
            run_git("fetch", "--depth=1", "origin", PINNED_REVISION)

        run_git("checkout", "--detach", PINNED_REVISION)

    target_dir: Path = (
        RETRO_GO_DIR / "components/retro-go/targets" / TARGET_PROFILE.name
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    target_filenames: tuple[str, ...] = ("config.h", "env.py", "sdkconfig")
    for target_filename in target_filenames:
        (target_dir / target_filename).write_bytes(
            (TARGET_PROFILE / target_filename).read_bytes()
        )

    target_include: str = f'#include "targets/{TARGET_PROFILE.name}/config.h"'
    selector_contents: str = target_selector.read_text()
    if target_include not in selector_contents:
        selector_anchor: str = "#elif defined(RG_TARGET_ESP32_S3_DEVKIT)\n"
        if selector_anchor not in selector_contents:
            raise SystemExit("The pinned Retro-Go target selector has changed.")

        target_selector.write_text(
            selector_contents.replace(
                selector_anchor,
                f"#elif defined(RG_TARGET_{TARGET_PROFILE.name.upper()})\n"
                f"{target_include}\n{selector_anchor}",
                1,
            )
        )

    apply_source_change(
        RETRO_GO_DIR / "launcher/main/gui.c",
        ".start_screen = rg_settings_get_number(NS_APP, SETTING_START_SCREEN, START_SCREEN_AUTO),",
        ".start_screen = rg_settings_get_number(NS_APP, SETTING_START_SCREEN, START_SCREEN_BROWSER),",
    )

    apply_source_change(
        RETRO_GO_DIR / "launcher/main/applications.c",
        '''    application("Nintendo Entertainment System", "nes", "nes fc fds nsf zip", "retro-core", 16);
    application("Super Nintendo", "snes", "smc sfc zip", "retro-core", 0);
    application("Nintendo Gameboy", "gb", "gb gbc zip", "retro-core", 0);
    application("Nintendo Gameboy Color", "gbc", "gbc gb zip", "retro-core", 0);''',
        '''    application("Nintendo Gameboy", "gb", "gb gbc zip", "retro-core", 0);
    application("Nintendo Gameboy Color", "gbc", "gbc gb zip", "retro-core", 0);
    application("Nintendo Entertainment System", "nes", "nes fc fds nsf zip", "retro-core", 16);
    application("Super Nintendo", "snes", "smc sfc zip", "retro-core", 0);''',
    )


if __name__ == "__main__":
    main()
