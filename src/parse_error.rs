/// Failure to parse a single canonical ISA instruction.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ParseInstructionError {
    Empty,
    InvalidSyntax,
}

impl std::fmt::Display for ParseInstructionError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(match self {
            Self::Empty => "empty instruction",
            Self::InvalidSyntax => "invalid canonical instruction syntax or operand",
        })
    }
}

impl std::error::Error for ParseInstructionError {}
