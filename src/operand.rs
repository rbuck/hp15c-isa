/// A validated decimal digit.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Digit(u8);

impl Digit {
    pub const fn new(value: u8) -> Option<Self> {
        if value <= 9 { Some(Self(value)) } else { None }
    }

    pub const fn value(self) -> u8 {
        self.0
    }
}

/// Direct HP-15C program labels.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Label {
    A,
    B,
    C,
    D,
    E,
    Digit(Digit),
    Decimal(Digit),
}
/// Identity of one of the five architectural matrices.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MatrixId {
    A,
    B,
    C,
    D,
    E,
}

/// Register addressing forms.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Register {
    Digit(Digit),
    Decimal(Digit),
    Index,
    Indirect,
}

/// Arithmetic performed without dropping the operand stack.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum StorageOperation {
    Add,
    Subtract,
    Multiply,
    Divide,
}

/// A validated architectural display precision.
///
/// All three display modes accept operands from 0 to 9.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DisplayPrecision(u8);

impl DisplayPrecision {
    pub const MIN: Self = Self(0);
    pub const MAX: Self = Self(9);

    pub const fn new(value: u8) -> Option<Self> {
        if value <= Self::MAX.0 {
            Some(Self(value))
        } else {
            None
        }
    }

    pub const fn value(self) -> u8 {
        self.0
    }
}

/// Selects a flag directly or through the index register.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum FlagSelector {
    Direct(Digit),
    Index,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn digit_and_precision_ranges() {
        for value in 0..=u8::MAX {
            assert_eq!(
                Digit::new(value).map(Digit::value),
                (value <= 9).then_some(value)
            );
            assert_eq!(
                DisplayPrecision::new(value).map(DisplayPrecision::value),
                (value <= 9).then_some(value)
            );
        }
    }
}
