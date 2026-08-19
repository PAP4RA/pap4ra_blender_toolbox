// src-rust\src\debug.rs

use tracing::{error, info, instrument};
use tracing_appender::rolling;
use tracing_subscriber::fmt;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::util::SubscriberInitExt;

pub fn init_tracing() -> tracing_appender::non_blocking::WorkerGuard {
    // 日別で "./logs/app.log.YYYY-MM-DD" 形式でファイル出力する設定
    let file_appender = rolling::never("./logs", "app.log");
    let (non_blocking, guard) = tracing_appender::non_blocking(file_appender);

    tracing_subscriber::registry()
        .with(fmt::layer().with_ansi(false).with_writer(non_blocking))
        .init();

    guard
}

// #[instrument]
// pub fn process_data(value: i32) {
//     info!(target: "app", value = value, "処理を開始します");
//     info!("処理が完了しました");
// }

// pub fn run_debug() {
//     info!("アプリケーションを起動しました");
//     process_data(42);
//     error!("エラーログの例です");
// }
