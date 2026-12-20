#[path="edit/codex-rs/http-client/src/ac.rs"]
mod ac;
fn main() {
    let op = std::env::args().nth(1).unwrap();
    println!("{}", match op.as_str() {
        "write" => ac::enter("write"),
        "stop" => ac::halt("first"),
        "active" => ac::active(),
        _ => false,
    });
}
