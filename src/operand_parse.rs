use crate::{Digit, DisplayPrecision, FlagSelector, Label, MatrixId, Register, StorageOperation};

pub(crate) trait ParseOperand: Sized {
    fn parse_operand(token: &str) -> Option<Self>;
}

impl ParseOperand for Digit {
    fn parse_operand(token: &str) -> Option<Self> {
        match token.as_bytes() {
            [b @ b'0'..=b'9'] => Self::new(*b - b'0'),
            _ => None,
        }
    }
}

impl ParseOperand for DisplayPrecision {
    fn parse_operand(token: &str) -> Option<Self> {
        Self::new(Digit::parse_operand(token)?.value())
    }
}

impl ParseOperand for Label {
    fn parse_operand(token: &str) -> Option<Self> {
        Some(match token {
            "A" => Self::A,
            "B" => Self::B,
            "C" => Self::C,
            "D" => Self::D,
            "E" => Self::E,
            _ => match token.strip_prefix('.') {
                Some(digit) => Self::Decimal(Digit::parse_operand(digit)?),
                None => Self::Digit(Digit::parse_operand(token)?),
            },
        })
    }
}

impl ParseOperand for MatrixId {
    fn parse_operand(token: &str) -> Option<Self> {
        Some(match token {
            "A" => Self::A,
            "B" => Self::B,
            "C" => Self::C,
            "D" => Self::D,
            "E" => Self::E,
            _ => return None,
        })
    }
}

impl ParseOperand for Register {
    fn parse_operand(token: &str) -> Option<Self> {
        Some(match token {
            "I" => Self::Index,
            "(I)" => Self::Indirect,
            _ => match token.strip_prefix('.') {
                Some(digit) => Self::Decimal(Digit::parse_operand(digit)?),
                None => Self::Digit(Digit::parse_operand(token)?),
            },
        })
    }
}

impl ParseOperand for StorageOperation {
    fn parse_operand(token: &str) -> Option<Self> {
        Some(match token {
            "+" => Self::Add,
            "-" => Self::Subtract,
            "*" => Self::Multiply,
            "/" => Self::Divide,
            _ => return None,
        })
    }
}

impl ParseOperand for FlagSelector {
    fn parse_operand(token: &str) -> Option<Self> {
        if token == "I" {
            Some(Self::Index)
        } else {
            Digit::parse_operand(token).map(Self::Direct)
        }
    }
}

pub(crate) fn parse_operand<T: ParseOperand>(
    token: &str,
) -> Result<T, crate::ParseInstructionError> {
    T::parse_operand(token).ok_or(crate::ParseInstructionError::InvalidSyntax)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn matrix_identity_roundtrip() {
        for (token, id) in [
            ("A", MatrixId::A),
            ("B", MatrixId::B),
            ("C", MatrixId::C),
            ("D", MatrixId::D),
            ("E", MatrixId::E),
        ] {
            assert_eq!(MatrixId::parse_operand(token), Some(id));
            assert_eq!(id.to_string(), token);
        }
        for token in ["", "a", "F", "0", ".0", "I", "(I)", " A", "AA"] {
            assert_eq!(MatrixId::parse_operand(token), None);
        }
    }
}
