"""Fork experiments from gbdev's new-test issues. See PROPOSED.md for sources."""

from test import CGB, DMG, SGB, Test
from testroms import wilbertpol


SKETCHTESTS = "https://github.com/Ashiepaws/sketchtests"
MBC30 = "https://github.com/ZoomTen/mbc30test"
WHICHBOOT = "https://github.com/nitro2k01/whichboot.gb"

all = [
    Test("sketchtests/cpu/instr/daa.gb", runtime=1.5, url=SKETCHTESTS,
         description="Checks the decimal adjust accumulator instruction."),
    Test("sketchtests/interrupts/interrupt_priority.gb", runtime=1.5, url=SKETCHTESTS,
         description="Checks priority when multiple interrupts are pending."),
    Test("sketchtests/other/model_detector.gb", runtime=1.5, url=SKETCHTESTS,
         description="Checks that the model detector identifies a DMG."),
    Test("sram128/sram128.gb", runtime=3.5, url="https://git.bstream.run/evie/sram128",
         description="Reads and writes all 16 banks of a 128 KiB MBC5 save."),
    Test("tpp1/testrom.gb", model=CGB, runtime=2.5, url="https://github.com/aaaaaa123456789/tpp1",
         description="INFO only. Shows the TPP1 power-on checks before the interactive menu."),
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
