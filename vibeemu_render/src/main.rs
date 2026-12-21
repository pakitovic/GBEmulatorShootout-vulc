//! Write changed 160x144 RGB frames to stdout. The shootout's Python test
//! objects perform all scoring and encode the selected frame as a PNG.

use std::error::Error;
use std::io::{self, Write};
use std::{env, fs};

use vibe_emu_core::gameboy::{FrameSource, RunStop, SCREEN_HEIGHT, SCREEN_WIDTH};
use vibe_emu_core::{Cartridge, GameBoy, Model};

const DOTS_PER_FRAME: u64 = 154 * 456;

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args().collect();
    let [_, path, model, samples] = args.as_slice() else {
        return Err("Usage: vibeemu-render <rom> DMG|CGB|SGB <tenths-of-a-second>".into());
    };
    let model = match model.as_str() {
        "DMG" => Model::Dmg(Default::default()),
        "CGB" => Model::Cgb(Default::default()),
        "SGB" => Model::Sgb,
        _ => return Err(format!("Unsupported model: {model}").into()),
    };
    let samples: u64 = samples.parse()?;
    // A memory-backed cartridge starts each test without reading or changing saves.
    let cart = Cartridge::try_from_bytes(fs::read(path)?)?;
    let mut gb = GameBoy::with_cartridge(model, cart, None)?;
    gb.set_dmg_palette([0xffffff, 0xaaaaaa, 0x555555, 0x000000]);

    let mut output = io::stdout().lock();
    let mut previous = Vec::new();
    let mut rgb = Vec::with_capacity(SCREEN_WIDTH * SCREEN_HEIGHT * 3);
    for sample in 1..=samples {
        let target = sample * u64::from(model.clock_hz()) / 10;
        // Sample at the first complete frame after the target. Bound the wait
        // even when the LCD is off, and resume after serial service points.
        let deadline = target + DOTS_PER_FRAME;
        while gb.elapsed_dots() < deadline {
            match gb.run_until_frame(deadline - gb.elapsed_dots()).stop {
                RunStop::Frame if gb.elapsed_dots() >= target => break,
                RunStop::Frame | RunStop::Serial | RunStop::Budget => {}
                RunStop::Fault => break,
                stop => return Err(format!("Unexpected stop: {stop:?}").into()),
            }
        }

        // GameArea removes the SGB border but retains host colors and masks.
        rgb.clear();
        for pixel in gb.frame(FrameSource::GameArea).rows().flatten() {
            rgb.extend_from_slice(&pixel.to_be_bytes()[1..]);
        }
        if rgb != previous {
            output.write_all(&rgb)?;
            std::mem::swap(&mut previous, &mut rgb);
        }
    }
    Ok(())
}
