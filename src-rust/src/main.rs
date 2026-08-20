// src-rust\src\main.rs

mod debug;
mod ipc;

use tracing::debug;

fn main() {
    let _guard = debug::init_tracing();

    debug!("---Rust IPC process started---");
    ipc::start_listener();
}
