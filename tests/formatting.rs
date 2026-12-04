use hp15c_isa::{
    Digit, DisplayPrecision, FlagSelector, Instruction, Label, Register, StorageOperation,
};

#[test]
fn canonical_instruction_formatting() {
    let d = Digit::new(5).unwrap();
    let cases = [
        (Instruction::Digit(d), "5"),
        (Instruction::DecimalPoint, "."),
        (Instruction::Subtract, "SUB"),
        (Instruction::Store(Register::Decimal(d)), "STO .5"),
        (
            Instruction::StoreArithmetic(StorageOperation::Add, Register::Digit(d)),
            "STO + 5",
        ),
        (
            Instruction::RecallArithmetic(StorageOperation::Divide, Register::Indirect),
            "RCL / (I)",
        ),
        (Instruction::Goto(Label::A), "GTO A"),
        (Instruction::GotoIndex, "GTO I"),
        (Instruction::CallIndex, "GSB I"),
        (Instruction::TestXEqZero, "TEQ X, 0"),
        (Instruction::TestXEqY, "TEQ X, Y"),
        (Instruction::Fix(DisplayPrecision::new(5).unwrap()), "FIX 5"),
        (Instruction::SetFlag(FlagSelector::Index), "SF I"),
    ];
    for (instruction, expected) in cases {
        assert_eq!(instruction.to_string(), expected);
    }
}
