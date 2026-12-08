use hp15c_isa::profiles::hp15c::{KEYCAPS, PhysicalKey};

#[test]
fn historical_positions_and_legends() {
    assert_eq!(KEYCAPS.len(), 111);
    assert_eq!(PhysicalKey::Digit7.keycode(), 7);
    assert_eq!(PhysicalKey::Digit7.position_code(), 17);
    assert_eq!(PhysicalKey::ShiftF.position_code(), 42);
    assert_eq!(PhysicalKey::ShiftG.position_code(), 43);
    assert_eq!(PhysicalKey::Enter.position_code(), 36);
    assert_eq!(PhysicalKey::Exp.legends()[0].unwrap().html, "e<sup>x</sup>");
}
