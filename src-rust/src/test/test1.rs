// src-rust\src\test\test1.rs

use crate::protocol::{Request, Response};
use tracing::debug;

pub fn handle_test1(req: Request) -> Response {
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
