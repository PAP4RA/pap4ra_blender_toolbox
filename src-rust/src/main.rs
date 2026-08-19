// src-rust\src\main.rs

mod debug;

use tracing::info;

fn main() {
    // WorkerGuard をスコープ内で保持します（main関数の終了時までログの書き出し処理を保持するため）
    let _guard = debug::init_tracing();

    info!("hoge");
    let hoge = "fuga";
    info!(?hoge);

    // debug.rs の処理を実行します
    // debug::run_debug();
}
