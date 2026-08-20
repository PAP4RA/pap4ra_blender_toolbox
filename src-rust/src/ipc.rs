// src-rust/src/ipc.rs

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::io::{self, BufRead, Write};
use tracing::{debug, error};

// 受信リクエスト用構造体
#[allow(dead_code)]
#[derive(Debug, Deserialize)]
struct Request {
    id: String,
    action: String,
    params: Value,
}

// 返信レスポンス用構造体
#[derive(Debug, Serialize)]
struct Response {
    id: Option<String>,
    status: String,
    result: Option<Value>,
    error: Option<String>,
}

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
        "test1" => handle_test1(req),
        "test2" => handle_test2(req),
        "test3" => handle_test3(req),
        _ => Response {
            id: Some(req.id),
            status: "err".to_string(),
            result: None,
            error: Some(format!("Unknown action: {}", req.action)),
        },
    }
}

// test1 用のモックハンドラ関数
fn handle_test1(req: Request) -> Response {
    let msg = req.params["message"].as_str().unwrap_or("empty");
    debug!(payload = %msg, "Executing test1 mock function");

    Response {
        id: Some(req.id),
        status: "ok".to_string(),
        result: Some(serde_json::json!({
            "response": format!("test1 received message: {}", msg)
        })),
        error: None,
    }
}

// test2 用のモックハンドラ関数
fn handle_test2(req: Request) -> Response {
    let msg = req.params["message"].as_str().unwrap_or("empty");
    debug!(payload = %msg, "Executing test2 mock function");

    Response {
        id: Some(req.id),
        status: "ok".to_string(),
        result: Some(serde_json::json!({
            "response": format!("test2 received message: {}", msg)
        })),
        error: None,
    }
}

// test3 用のモックハンドラ関数
fn handle_test3(req: Request) -> Response {
    let msg = req.params["message"].as_str().unwrap_or("empty");
    debug!(payload = %msg, "Executing test3 mock function");

    Response {
        id: Some(req.id),
        status: "ok".to_string(),
        result: Some(serde_json::json!({
            "response": format!("test3 received message: {}", msg)
        })),
        error: None,
    }
}
