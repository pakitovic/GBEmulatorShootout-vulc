# Experimental tests in the vulc fork

Run these 61 rows alone with `--test-name=@proposed` or enter `@proposed` in
the **Test** field of the emulator workflow. The 57 scored rows use the
shootout's regular grayscale comparison. The four INFO rows capture the
screen without deciding whether it passes or fails.

| Upstream issue | ROM source | Rows | Expected display |
| --- | --- | ---: | --- |
| [#84](https://github.com/gbdev/GBEmulatorShootout/issues/84) | [sketchtests v0.2-alpha](https://github.com/Ashiepaws/sketchtests/releases/tag/v0.2-alpha) | 3 | DAA and interrupt priority report success. The model detector identifies DMG. |
| [#79](https://github.com/gbdev/GBEmulatorShootout/issues/79) | [SRAM128](https://git.bstream.run/evie/sram128) | 1 | All 16 banks pass. |
| [#50](https://github.com/gbdev/GBEmulatorShootout/issues/50) | [TPP1](https://github.com/aaaaaa123456789/tpp1/tree/1411e886d26a3f57ad9af743b083aadf03e7435d) | 1 | INFO captures the initial checks on CGB. The interactive menu requires input. |
| [#45](https://github.com/gbdev/GBEmulatorShootout/issues/45) | [MBC30 v1.1](https://github.com/ZoomTen/mbc30test/releases/tag/v1.1) | 2 | The same ROM cycles between separate ROM and SRAM tables. Each must match the author's corresponding MBC30 screen. |
| [#28](https://github.com/gbdev/GBEmulatorShootout/issues/28) | [Wilbert Pol's original tests](https://github.com/entrpntr/wilbertpol-tests/releases/tag/orig) | 50 | The ROM reports `TEST OK` or shows `OK` for every asserted register. |
| [#16](https://github.com/gbdev/GBEmulatorShootout/issues/16) | [Windesync-validate v1.0](https://github.com/nitro2k01/little-things-gb/releases/tag/Win-desync-v1.0) | 1 | The DMG output matches both check marks pixel for pixel. |
| [#11](https://github.com/gbdev/GBEmulatorShootout/issues/11) | [whichboot v1.1](https://github.com/nitro2k01/whichboot.gb/releases/tag/v1.1) | 3 | INFO shows boot state and hardware detection on DMG, CGB and SGB. |

## ROMs and references

The release archives supply the ROMs except for SRAM128 and TPP1. Both use
RGBDS 0.6.1. SRAM128 uses the build commands at revision
`78599217e563ca92fff9947ce99bc5c00e893287`. TPP1 uses the default Makefile
settings at the linked revision, including 16 MiB of ROM, 128 KiB of SRAM,
RTC and multi-level rumble. The bank data follows `padder.c`.

The TPP1 ROM prints `Continue` at tile (7, 17) after its initial checks.
`tpp1/continue.png` uses those eight glyphs from the ROM's public-domain
[`font.asm`](https://github.com/aaaaaa123456789/tpp1/blob/1411e886d26a3f57ad9af743b083aadf03e7435d/testrom/font.asm).
This prompt identifies the INFO screen even when individual checks fail.
A launch dialog or timeout before the prompt leaves the cell without a result.

The sketchtests and SRAM128 references are the authors' example screens
sampled at 160×144 with nearest-neighbor scaling. For sketchtests, the
runner compares every pixel of the title and verdict strings on tile rows
1 and 3. Unused tiles vary across emulators. The full screen stays visible
in the report. Windesync uses the author's
[DMG screenshot](https://github.com/nitro2k01/little-things-gb/tree/main/windesync-validate/images)
at native size. Its three shades map one-to-one at all 23,040 pixels to
`windesync-reference-sgb.png`. The DMG palette keeps the dark shade within
the normal comparison tolerance.

The [Wilbert Pol source archive](wilbertpol/source.zip) includes the original
Makefile, assembly and font from
[entrpntr/wilbertpol-tests](https://github.com/entrpntr/wilbertpol-tests/tree/e6ce6a46009710101c1b85fae964878fec04236f).
Use WLA-DX 9.6 to build it. See the [GPL license](wilbertpol/COPYING).
Files ending in `-C.gb` run on CGB. The other tests run on DMG.

[WilbertTest](wilbertpol.py) compares only the verdict area. For ten ROMs
this is the `TEST OK` message on tile row 1. For the other forty it covers
rows 8 through 17, including the entire assertion table and failure line.
Each reference uses `common/font.bin` and the layout in `common/common.s`.
The letters in its filename identify the registers checked by the ROM's
`assert_*` instructions. The report retains the full screenshot, including
unasserted register values and any remaining sprites.
