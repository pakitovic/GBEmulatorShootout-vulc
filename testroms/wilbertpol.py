"""Wilbert Pol's additions to the original Mooneye GB tests."""

from test import CGB, DMG, Test


class WilbertTest(Test):
    def __init__(self, path, checks):
        # Compare either the TEST OK line or the whole assertion block,
        # including the area where TEST FAILED would appear. Leave incidental
        # register dumps and sprite positions out of the verdict.
        self.region = (0, 0, 160, 24) if checks == "ok" else (0, 64, 160, 144)
        super().__init__(
            "wilbertpol/" + path,
            model=CGB if path.endswith("-C.gb") else DMG,
            runtime=5.0 if "timing_sprites" in path else 2.0,
            result=f"wilbertpol/{checks}.png",
            url="https://github.com/entrpntr/wilbertpol-tests/blob/main/wilbertpol/" + path[:-3] + ".s",
        )

    def checkResult(self, screenshot):
        return super().checkResult(screenshot.crop(self.region))


all = [
    WilbertTest("gpu/hblank_ly_scx_timing-C.gb", "ok"),
    WilbertTest("gpu/hblank_ly_scx_timing_nops.gb", "ok"),
    WilbertTest("gpu/hblank_ly_scx_timing_variant_nops.gb", "ok"),
    WilbertTest("gpu/intr_0_timing.gb", "BCDE"),
    WilbertTest("gpu/intr_1_timing.gb", "ABHL"),
    WilbertTest("gpu/intr_2_mode0_scx1_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx2_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx3_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx4_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx5_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx6_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx7_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_scx8_timing_nops.gb", "BCDE"),
    WilbertTest("gpu/intr_2_mode0_timing_sprites_nops.gb", "ok"),
    WilbertTest("gpu/intr_2_mode0_timing_sprites_scx1_nops.gb", "ok"),
    WilbertTest("gpu/intr_2_mode0_timing_sprites_scx2_nops.gb", "ok"),
    WilbertTest("gpu/intr_2_mode0_timing_sprites_scx3_nops.gb", "ok"),
    WilbertTest("gpu/intr_2_mode0_timing_sprites_scx4_nops.gb", "ok"),
    WilbertTest("gpu/intr_2_timing.gb", "ABCDEHL"),
    WilbertTest("gpu/lcdon_mode_timing.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly00_01_mode0_2.gb", "BCDEHL"),
    WilbertTest("gpu/ly00_mode0_2-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly00_mode1_0-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly00_mode1_2-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly00_mode2_3.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly00_mode3_0.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly143_144_145.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly143_144_152_153.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly143_144_mode0_1.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly143_144_mode3_0.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_0-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_0-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_0_write-C.gb", "BCDEHL"),
    WilbertTest("gpu/ly_lyc_0_write-GS.gb", "BCDEHL"),
    WilbertTest("gpu/ly_lyc_144-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_144-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_153-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_153-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_lyc_153_write-C.gb", "BCDEHL"),
    WilbertTest("gpu/ly_lyc_153_write-GS.gb", "BCDEHL"),
    WilbertTest("gpu/ly_lyc_write-C.gb", "ABCDEHL"),
    WilbertTest("gpu/ly_lyc_write-GS.gb", "ABCDEHL"),
    WilbertTest("gpu/ly_new_frame-C.gb", "AFBCDEHL"),
    WilbertTest("gpu/ly_new_frame-GS.gb", "AFBCDEHL"),
    WilbertTest("gpu/stat_write_if-C.gb", "ok"),
    WilbertTest("gpu/stat_write_if-GS.gb", "ok"),
    WilbertTest("gpu/vblank_if_timing.gb", "BCDEH"),
    WilbertTest("timer/timer_if.gb", "BCDEHL"),
]
