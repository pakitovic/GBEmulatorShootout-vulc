from util import *
from emulator import Emulator
from test import *
import os


class WATaBoy(Emulator):
    def __init__(self):
        super().__init__("WATaBoy", "https://github.com/EnergeticBark/WATaBoy", startup_time=0.6)
        self.title_check = lambda title: title.lower().startswith("wataboy")
        self.speed = 10.0

    def setup(self):
        downloadGithubRelease("EnergeticBark/WATaBoy", "downloads/wataboy.zip",
                              filter=lambda name: name == "win-x86_64.zip", require_asset=True)
        extract("downloads/wataboy.zip", "emu/wataboy")
        setDPIScaling("emu/wataboy/native-interp.exe")

    def startProcess(self, rom, *, model, required_features):
        if model != DMG:
            return None

        return subprocess.Popen([os.path.abspath("emu/wataboy/native-interp.exe"), os.path.abspath(rom)],
                                cwd="emu/wataboy")
