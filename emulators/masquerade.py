
from configparser import ConfigParser
import os
import subprocess
from pathlib import Path
import PIL.Image

from util import download, downloadGithubRelease, extract, getScreenshot, setDPIScaling, setupMesa
from emulator import Emulator
from test import CGB, DMG, PCM, SGB

ROOT_DIR = Path(__file__).resolve().parent
BASE_DIR = ROOT_DIR.parent / "emu" / "masquerade"
CONFIG_PATH = BASE_DIR / "assets" / "CONFIG.ini"


class Masquerade(Emulator):
    def __init__(self):
        super().__init__(
            "Masquerade",
            "https://github.com/Kotambail-Hegde/Masquerade-Emulator",
            startup_time=3.0,
            features={PCM}
        )

    def setup(self):
        downloadGithubRelease(
            "Kotambail-Hegde/Masquerade-Emulator",
            "downloads/masquerade.zip",
            filter=lambda n: n.startswith("masquerade-windows-") and n.endswith(".zip"),
            require_asset=True
        )

        extract("downloads/masquerade.zip", str(BASE_DIR))
        if os.environ.get("GITHUB_ACTIONS") == "true":
            # The hosted Windows runner lacks a suitable OpenGL driver.
            setupMesa(str(BASE_DIR))

        bios_dir = BASE_DIR / "assets"
        download("https://gbdev.gg8.se/files/roms/bootroms/cgb_boot.bin",
                 str(bios_dir / "gbc" / "bios" / "cgb_boot.bin"))
        download("https://gbdev.gg8.se/files/roms/bootroms/dmg_boot.bin",
                 str(bios_dir / "gb" / "bios" / "dmg_boot.bin"))
        download("https://gbdev.gg8.se/files/roms/bootroms/sgb2_boot.bin",
                 str(bios_dir / "sgb2" / "bios" / "sgb2_boot.bin"))

        self.executable = BASE_DIR / "masquerade.exe"
        if not self.executable.is_file():
            raise FileNotFoundError(self.executable)
        setDPIScaling(str(self.executable))

        # Retain the release's paths and defaults for unrelated systems.
        self.config = ConfigParser(interpolation=None)
        self.config.optionxform = str
        with CONFIG_PATH.open(encoding="utf-8-sig") as f:
            self.config.read_file(f)
        self.config["internal"]["_first_boot_bios_prompt_done"] = "true"
        self.config["mods"].update({
            "_MUTE_AUDIO": "true", "_VIDEO_EFFECTS": "NEAREST_FILTER",
            "_MAINTAIN_ASPECT_RATIO": "true", "_XFPS": "500",
        })
        self.config["gb_gbc"].update({
            "_force_gb_palette": "Black/White", "_enable_cgb_color_correction": "false",
            "_gb_ghosting": "0", "_gbc_ghosting": "0",
        })

    def startProcess(self, rom, *, model, required_features):
        self.sgb = model == SGB
        # The SGB2 boot sequence and border render more slowly under Mesa.
        self.startup_time = 15.0 if self.sgb else 5.0
        # Pixels are already doubled. Keep the entire window on a 1024x768 desktop.
        self.config["mods"]["_XSCALE"] = "1" if self.sgb else "2"
        self.config["gb_gbc"].update({
            "_force_gbc_for_gb": str(model == CGB).lower(),
            "_force_gb_for_gbc": str(model == DMG).lower(),
            "_force_sgb": str(self.sgb).lower(),
        })
        with CONFIG_PATH.open("w", encoding="utf-8") as f:
            self.config.write(f, space_around_delimiters=False)

        return subprocess.Popen(
            [str(self.executable), str(Path(rom).resolve())],
            cwd=str(BASE_DIR)
        )

    def getScreenshot(self):
        img = getScreenshot(self.title_check)
        if img is None:
            return None

        w, h = img.size
        # The renderer centers an aspect-correct image below the 20px menu.
        size = (256, 224) if self.sgb else (160, 144)
        scale = min(w / size[0], (h - 20) / size[1])
        if scale < 1:
            return None
        width, height = (round(scale * n) for n in size)
        left, top = (w - width) // 2, (h + 20 - height) // 2
        frame = img.crop((left, top, left + width, top + height)).resize(size, PIL.Image.Resampling.NEAREST)
        return frame.crop((48, 40, 208, 184)) if self.sgb else frame
