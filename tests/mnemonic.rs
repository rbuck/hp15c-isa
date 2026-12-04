use hp15c_isa::{Digit, Instruction, Label, Mnemonic, Register, StorageOperation};

#[test]
fn shared_mnemonic_identities() {
    let digit = Digit::new(0).unwrap();
    let register = Register::Digit(digit);
    assert_eq!(Instruction::Store(register).mnemonic(), Mnemonic::Sto);
    assert_eq!(
        Instruction::StoreArithmetic(StorageOperation::Add, register).mnemonic(),
        Mnemonic::Sto
    );
    assert_eq!(Instruction::Goto(Label::A).mnemonic(), Mnemonic::Gto);
    assert_eq!(Instruction::GotoIndex.mnemonic(), Mnemonic::Gto);
    assert_eq!(Instruction::TestXEqZero.mnemonic(), Mnemonic::Teq);
    assert_eq!(Instruction::TestXEqY.mnemonic(), Mnemonic::Teq);
}

#[test]
fn canonical_mnemonic_tokens() {
    assert_eq!(Instruction::Subtract.mnemonic().as_str(), "SUB");
    assert_eq!(Instruction::DecimalPoint.mnemonic().as_str(), ".");
    assert_eq!(Mnemonic::Digit.as_str(), "");
    assert_eq!(
        Instruction::Digit(Digit::new(5).unwrap()).mnemonic(),
        Mnemonic::Digit
    );
}
