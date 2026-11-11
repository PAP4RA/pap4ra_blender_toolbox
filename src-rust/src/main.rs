// src-rust/src/main.rs

mod debug;
mod handlers;
mod ipc;
mod protocol;
mod test;

use tracing::debug;

fn main() {
    let _guard = debug::init_tracing();

    debug!("---Rust IPC process started---");
    ipc::start_listener();
}
