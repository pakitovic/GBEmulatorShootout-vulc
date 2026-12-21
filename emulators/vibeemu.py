"""Run the pinned vibe-emu-core library without a window or audio device."""

import os
from pathlib import Path
import subprocess
import time

from PIL import Image

from emulator import Emulator, TestResult
from test import PCM


RENDER_DIR = Path(__file__).resolve().parents[1] / "vibeemu_render"
SCREEN_SIZE = (160, 144)
FRAME_BYTES = SCREEN_SIZE[0] * SCREEN_SIZE[1] * 3


class VibeEmu(Emulator):
    def __init__(self):
        super().__init__("vibeEmu", "https://github.com/vulcandth/vibeEmu", features=(PCM,))

    def setup(self):
        target = RENDER_DIR / "target"
        subprocess.run(
            ["cargo", "build", "--locked", "--release", "--target-dir", target],
            cwd=RENDER_DIR, check=True,
        )
        executable = "vibeemu-render.exe" if os.name == "nt" else "vibeemu-render"
        self.render_exe = target / "release" / executable

    def run(self, test):
        print("Running %s on %s" % (test, self))
        # Use Emulator.run's time budget and 100 ms polling interval in
        # emulated time. The core starts in its post-boot state.
        samples = round((test.runtime / self.speed + self.startup_time + 5) * 10)
        start = time.monotonic()
        frames = subprocess.run(
            [self.render_exe, test.rom, test.model, str(samples)],
            check=True, stdout=subprocess.PIPE, timeout=60 + test.runtime,
        ).stdout
        if not frames or len(frames) % FRAME_BYTES:
            raise ValueError("Invalid RGB output from vibeemu-render")

        for offset in range(0, len(frames), FRAME_BYTES):
            screenshot = Image.frombytes("RGB", SCREEN_SIZE, frames[offset:offset + FRAME_BYTES])
            result = test.checkResult(screenshot)
            if result is not None:
                break
        return TestResult(
            result=result or test.getDefaultResult(), screenshot=screenshot,
            startuptime=0, runtime=time.monotonic() - start,
        )

    def getRunTimeFor(self, test):
        # The window-based runtime probe does not apply to a headless core.
        return None

    def measureStartupTime(self, *, model):
        return 0.0, None
