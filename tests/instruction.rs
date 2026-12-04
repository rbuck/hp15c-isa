use hp15c_isa::{
    Digit, DisplayPrecision, FlagSelector, Instruction, Label, Register, StorageOperation,
};

#[test]
fn public_instruction_types() {
    let digit = Digit::new(5).unwrap();
    let register = Register::Decimal(digit);
    let instruction = Instruction::StoreArithmetic(StorageOperation::Add, register);
    let copied = instruction;
    assert_eq!(instruction, copied);
    assert_ne!(instruction, Instruction::Store(register));
    assert_ne!(Instruction::Digit(digit), Instruction::DecimalPoint);
    assert_ne!(Instruction::Label(Label::A), Instruction::Goto(Label::A));
    assert_ne!(Instruction::GotoIndex, Instruction::CallIndex);
    assert_ne!(
        Instruction::SetFlag(FlagSelector::Index),
        Instruction::ClearFlag(FlagSelector::Index)
    );
    let precision = DisplayPrecision::new(4).unwrap();
    assert_ne!(Instruction::Fix(precision), Instruction::Sci(precision));
}
