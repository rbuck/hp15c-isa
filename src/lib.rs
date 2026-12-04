#[path = "generated/instruction.rs"]
mod instruction;
mod operand;
mod operand_display;
mod operand_parse;
mod parse_error;
pub mod profiles;

pub use instruction::{Instruction, Mnemonic};
pub use operand::{
    Digit, DisplayPrecision, FlagSelector, Label, MatrixId, Register, StorageOperation,
};
pub use parse_error::ParseInstructionError;
