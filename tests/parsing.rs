use hp15c_isa::{Digit, Instruction, ParseInstructionError, Register, StorageOperation};

#[test]
fn semantic_identity() {
    assert_eq!("SUB".parse(), Ok(Instruction::Subtract));
    assert_eq!("GTO I".parse(), Ok(Instruction::GotoIndex));
    assert_eq!("TEQ X, 0".parse(), Ok(Instruction::TestXEqZero));
    assert_eq!(
        "STO + 0".parse(),
        Ok(Instruction::StoreArithmetic(
            StorageOperation::Add,
            Register::Digit(Digit::new(0).unwrap()),
        ))
    );
}

#[test]
fn invalid_forms() {
    assert_eq!(
        " ".parse::<Instruction>(),
        Err(ParseInstructionError::Empty)
    );
    for form in [
        "SUBTRACT",
        "sub",
        "12",
        "1.5",
        "STO 10",
        "STO +",
        "GTO F",
        "FIX 10",
        "TEQ X,0",
        "ADD 1",
        "ADD # comment",
        "SF -1",
        "STO .10",
    ] {
        assert_eq!(
            form.parse::<Instruction>(),
            Err(ParseInstructionError::InvalidSyntax)
        );
    }
}
