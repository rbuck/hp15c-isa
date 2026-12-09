/// A validated decimal digit.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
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
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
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
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum MatrixId {
    A,
    B,
    C,
    D,
    E,
}

/// Register addressing forms.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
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

/// A validated architectural format precision.
///
/// All three display modes accept operands from 0 to 9.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub struct FormatPrecision(u8);

impl FormatPrecision {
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
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum FlagSelector {
    Direct(Digit),
    Index,
}

#[cfg(test)]
mod tests {
    use super::*;

    fn assert_ordered<T: Ord + std::fmt::Debug>(values: &[T]) {
        for (i, left) in values.iter().enumerate() {
            for (j, right) in values.iter().enumerate() {
                assert_eq!(left.cmp(right), i.cmp(&j));
                assert_eq!(left.partial_cmp(right), Some(i.cmp(&j)));
            }
        }
    }

    #[test]
    fn operand_ordering() {
        let digits: Vec<_> = (0..=9).map(|n| Digit::new(n).unwrap()).collect();
        assert_ordered(&digits);
        let precisions: Vec<_> = (0..=9).map(|n| FormatPrecision::new(n).unwrap()).collect();
        assert_ordered(&precisions);

        let mut labels = vec![Label::A, Label::B, Label::C, Label::D, Label::E];
        labels.extend(digits.iter().copied().map(Label::Digit));
        labels.extend(digits.iter().copied().map(Label::Decimal));
        assert_ordered(&labels);

        assert_ordered(&[
            MatrixId::A,
            MatrixId::B,
            MatrixId::C,
            MatrixId::D,
            MatrixId::E,
        ]);

        let mut registers: Vec<_> = digits.iter().copied().map(Register::Digit).collect();
        registers.extend(digits.iter().copied().map(Register::Decimal));
        registers.extend([Register::Index, Register::Indirect]);
        assert_ordered(&registers);

        let mut flags: Vec<_> = digits.iter().copied().map(FlagSelector::Direct).collect();
        flags.push(FlagSelector::Index);
        assert_ordered(&flags);
    }

    #[test]
    fn digit_and_precision_ranges() {
        for value in 0..=u8::MAX {
            assert_eq!(
                Digit::new(value).map(Digit::value),
                (value <= 9).then_some(value)
            );
            assert_eq!(
                FormatPrecision::new(value).map(FormatPrecision::value),
                (value <= 9).then_some(value)
            );
        }
    }
}
