"""Fork experiments from gbdev's new-test issues. See PROPOSED.md for sources."""

from pathlib import Path

from PIL import Image

from test import CGB, DMG, INFO, PASS, SGB, Test
from testroms import wilbertpol
from util import compareImage


SKETCHTESTS = "https://github.com/Ashiepaws/sketchtests"
MBC30 = "https://github.com/ZoomTen/mbc30test"
WHICHBOOT = "https://github.com/nitro2k01/whichboot.gb"


class SketchTest(Test):
    def __init__(self, path, title, verdict, description):
        super().__init__("sketchtests/" + path, runtime=1.5, url=SKETCHTESTS,
                         description=description)
        # The ROM writes two strings at tile (1, 1) and (1, 3). Unused
        # background tiles can differ even when both strings are correct.
        self.regions = [(8, y, 8 + 8 * len(text), y + 8)
                        for y, text in [(8, title), (24, verdict)]]
        self.expected = [self.pass_result[0].crop(box) for box in self.regions]

    def checkResult(self, screenshot):
        for box, reference in zip(self.regions, self.expected):
            if not compareImage(screenshot.crop(box), reference):
                return None
        return PASS


class TPP1Test(Test):
    def __init__(self):
        super().__init__("tpp1/testrom.gb", model=CGB, runtime=2.5,
                         url="https://github.com/aaaaaa123456789/tpp1",
                         description="INFO only. Shows the TPP1 power-on checks before the interactive menu.")
        self.prompt = Image.open(Path(self.rom).with_name("continue.png"))

    def checkResult(self, screenshot):
        # The ROM writes "Continue" after the checks, regardless of outcome.
        # A window alone can be an unsupported cartridge dialog.
        if screenshot.size == (160, 144) and compareImage(screenshot.crop((56, 136, 120, 144)), self.prompt):
            return INFO
        return None

    def getDefaultResult(self):
        return None


all = [
    SketchTest("cpu/instr/daa.gb", "daa.gb", "Test OK!",
               "Checks the decimal adjust accumulator instruction."),
    SketchTest("interrupts/interrupt_priority.gb", "interrupt_priority", "Test OK!",
               "Checks priority when multiple interrupts are pending."),
    SketchTest("other/model_detector.gb", "model_detector", "DMG",
               "Checks that the model detector identifies a DMG."),
    Test("sram128/sram128.gb", runtime=3.5, url="https://git.bstream.run/evie/sram128",
         description="Reads and writes all 16 banks of a 128 KiB MBC5 save."),
    TPP1Test(),
    # The cartridge alternates between two different bank tables.
    Test("mbc30test/MBC3_Test.gbc (ROM)", rom="mbc30test/MBC3_Test.gbc",
         result="mbc30test/rom.png", runtime=5.5, url=MBC30,
         description="Checks MBC30 access to all 4 MiB of ROM."),
    Test("mbc30test/MBC3_Test.gbc (SRAM)", rom="mbc30test/MBC3_Test.gbc",
         result="mbc30test/sram.png", runtime=10.5, url=MBC30,
         description="Checks MBC30 access to all 64 KiB of SRAM."),
    Test("windesync/windesync-validate.gb", runtime=1.5,
         url="https://github.com/nitro2k01/little-things-gb/tree/main/windesync-validate",
         description="Checks the extra pixel when the DMG window is disabled mid-frame."),
] + [
    Test(f"whichboot/whichboot.gb ({label})", rom="whichboot/whichboot.gb",
         model=model, runtime=1.5, url=WHICHBOOT,
         description="INFO only. Reports boot registers, timing, VRAM and likely boot ROM.")
    for model, label in [(DMG, "DMG"), (CGB, "GBC"), (SGB, "SGB")]
] + wilbertpol.all
