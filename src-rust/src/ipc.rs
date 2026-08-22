// src-rust/src/ipc.rs

use crate::handlers::window_launcher;
use crate::protocol::{Request, Response};
use crate::test::{test1, test2, test3};
use std::io::{self, BufRead, Write};
use tracing::{debug, error};

pub fn start_listener() {
    let stdin = io::stdin();
    let handle = stdin.lock();

    for line in handle.lines() {
        match line {
            Ok(msg) => {
                let trimmed = msg.trim();
                if trimmed.is_empty() {
                    continue;
                }

                debug!(received_message = %trimmed, "IPC message received");

                // 受信メッセージのパースとルーティング処理
                let response = match serde_json::from_str::<Request>(trimmed) {
                    Ok(req) => handle_request(req),
                    Err(e) => {
                        error!(error = %e, "Failed to parse JSON request");
                        Response {
                            id: None,
                            status: "err".to_string(),
                            result: None,
                            error: Some(format!("Invalid JSON format: {}", e)),
                        }
                    }
                };

                // 共通規格JSONのシリアライズと送信
                if let Ok(json_response) = serde_json::to_string(&response) {
                    println!("{}", json_response);
                    let _ = io::stdout().flush();
                }
            }
            Err(e) => {
                error!(error = %e, "Error reading from stdin");
                break;
            }
        }
    }
}

// アクションに応じた処理の振り分けを行う関数
fn handle_request(req: Request) -> Response {
    match req.action.as_str() {
        "test1" => test1::handle_test1(req),
        "test2" => test2::handle_test2(req),
        "test3" => test3::handle_test3(req),
        "wl_prepare" => window_launcher::handle_prepare(req),
        "wl_apply" => window_launcher::handle_apply(req),
        _ => Response {
            id: Some(req.id),
            status: "err".to_string(),
            result: None,
            error: Some(format!("Unknown action: {}", req.action)),
        },
    }
}
