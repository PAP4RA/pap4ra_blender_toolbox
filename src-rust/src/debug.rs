// src-rust/src/debug.rs

use std::io;
use std::path::PathBuf;
use time::UtcOffset;
use time::macros::format_description;
use tracing_appender::rolling;
use tracing_subscriber::Layer;
use tracing_subscriber::filter::LevelFilter;
use tracing_subscriber::fmt;
use tracing_subscriber::fmt::time::OffsetTime;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::util::SubscriberInitExt;

pub fn init_tracing() -> Option<tracing_appender::non_blocking::WorkerGuard> {
    let log_dir = dirs::data_local_dir()
        .map(|path| path.join("pbtd").join("logs"))
        .unwrap_or_else(|| PathBuf::from("./logs"));

    let file_appender = rolling::never(log_dir, "pbtd.log");
    let utc_offset = UtcOffset::from_hms(9, 0, 0).unwrap_or(UtcOffset::UTC);

    let timer = OffsetTime::new(
        utc_offset,
        format_description!("[year]-[month]-[day] [hour]:[minute]:[second] JST"),
    );

    if cfg!(debug_assertions) {
        let stderr_layer = fmt::layer()
            .with_ansi(false)
            .with_timer(timer.clone())
            .with_writer(io::stderr)
            .with_filter(LevelFilter::DEBUG);

        let file_layer = fmt::layer()
            .with_ansi(false)
            .with_timer(timer)
            .with_writer(file_appender)
            .with_filter(LevelFilter::DEBUG);

        tracing_subscriber::registry()
            .with(file_layer)
            .with(stderr_layer)
            .init();

        None
    } else {
        let (non_blocking, guard) = tracing_appender::non_blocking(file_appender);

        let stderr_layer = fmt::layer()
            .with_ansi(false)
            .with_timer(timer.clone())
            .with_writer(io::stderr)
            .with_filter(LevelFilter::WARN);

        let file_layer = fmt::layer()
            .with_ansi(false)
            .with_timer(timer)
            .with_writer(non_blocking)
            .with_filter(LevelFilter::WARN);

        tracing_subscriber::registry()
            .with(file_layer)
            .with(stderr_layer)
            .init();

        Some(guard)
    }
}
