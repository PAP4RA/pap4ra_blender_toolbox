// src-rust\src\test\test2.rs

use crate::protocol::{Request, Response};
use tracing::debug;

pub fn handle_test2(req: Request) -> Response {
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
