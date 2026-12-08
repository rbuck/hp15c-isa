//! Historical HP-15C compatibility profile.

#[path = "generated/keyboard.rs"]
mod keyboard;

pub use keyboard::PhysicalKey;

#[path = "generated/keystrokes.rs"]
mod keystrokes;

pub use keystrokes::keystrokes;

#[path = "generated/assets.rs"]
mod assets;

pub use assets::{KEYCAPS, Legend, MARKINGS, SYMBOLS};
