// src-rust/src/protocol.rs

use serde::{Deserialize, Serialize};
use serde_json::Value;

#[allow(dead_code)]
#[derive(Debug, Deserialize)]
pub struct Request {
    pub id: String,
    pub action: String,
    pub params: Value,
}

#[derive(Debug, Serialize)]
pub struct Response {
    pub id: Option<String>,
    pub status: String,
    pub result: Option<Value>,
    pub error: Option<String>,
}
