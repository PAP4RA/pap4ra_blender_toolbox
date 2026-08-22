// src-rust/src/window_launcher.rs

use crate::protocol::{Request, Response};
use serde::Deserialize;
use std::ffi::c_void;
use std::sync::Mutex;
use std::thread::sleep;
use std::time::Duration;
use windows::Win32::Foundation::{HWND, LPARAM};
use windows::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetWindowThreadProcessId, IsWindowVisible, SWP_NOZORDER, SetWindowPos,
};
use windows::core::BOOL;

// wl_prepare の params 受信用構造体
#[derive(Deserialize)]
struct PrepareParams {
    pid: u32,
}

// wl_apply の params 受信用構造体
#[derive(Deserialize)]
struct ApplyParams {
    x: i32,
    y: i32,
    width: i32,
    height: i32,
}

pub struct WLSessionState {
    pub target_pid: u32,
    pub before_hwnds: Vec<isize>,
}

// モジュール内でのみ参照・更新可能なローカルステート
static SESSION_STATE: Mutex<Option<WLSessionState>> = Mutex::new(None);

// 列挙コールバック用のコンテキスト構造体
struct EnumContext {
    target_pid: u32,
    hwnds: Vec<isize>,
}

// Win32 EnumWindows 用のコールバック関数
unsafe extern "system" fn enum_windows_proc(hwnd: HWND, lparam: LPARAM) -> BOOL {
    unsafe {
        let ctx = &mut *(lparam.0 as *mut EnumContext);
        let mut process_id: u32 = 0;
        GetWindowThreadProcessId(hwnd, Some(&mut process_id));

        // 対象 PID かつ 可視ウィンドウである HWND のみを収集
        if process_id == ctx.target_pid && IsWindowVisible(hwnd).as_bool() {
            ctx.hwnds.push(hwnd.0 as isize);
        }
    }
    BOOL::from(true)
}

// PID に属する可視 HWND 一覧を取得するヘルパー関数
fn get_hwnds_for_pid(pid: u32) -> Vec<isize> {
    let mut ctx = EnumContext {
        target_pid: pid,
        hwnds: Vec::new(),
    };
    unsafe {
        let _ = EnumWindows(
            Some(enum_windows_proc),
            LPARAM(&mut ctx as *mut EnumContext as isize),
        );
    }
    ctx.hwnds
}

pub fn handle_prepare(req: Request) -> Response {
    // req.params (serde_json::Value) から pid を抽出
    let params: PrepareParams = match serde_json::from_value(req.params) {
        Ok(p) => p,
        Err(e) => {
            return Response {
                id: Some(req.id),
                status: "err".to_string(),
                result: None,
                error: Some(format!("Invalid params for wl_prepare: {}", e)),
            };
        }
    };

    // 現在存在する HWND の一覧を取得
    let current_hwnds = get_hwnds_for_pid(params.pid);

    let state = WLSessionState {
        target_pid: params.pid,
        before_hwnds: current_hwnds,
    };

    // ローカルステートに保存
    if let Ok(mut guard) = SESSION_STATE.lock() {
        *guard = Some(state);
    }

    Response {
        id: Some(req.id),
        status: "ok".to_string(),
        result: None,
        error: None,
    }
}

pub fn handle_apply(req: Request) -> Response {
    // req.params (serde_json::Value) から x, y, width, height を抽出
    let params: ApplyParams = match serde_json::from_value(req.params) {
        Ok(p) => p,
        Err(e) => {
            return Response {
                id: Some(req.id),
                status: "err".to_string(),
                result: None,
                error: Some(format!("Invalid params for wl_apply: {}", e)),
            };
        }
    };

    // 保存しておいたステートを取り出す（取り出した後は None にしてクリア）
    let state = match SESSION_STATE.lock() {
        Ok(mut guard) => guard.take(),
        Err(_) => None,
    };

    let Some(state) = state else {
        return Response {
            id: Some(req.id),
            status: "err".to_string(),
            result: None,
            error: Some("Session state not found. Call prepare first.".to_string()),
        };
    };

    // リトライ
    let mut new_hwnds = Vec::new();
    for _ in 0..20 {
        let after_hwnds = get_hwnds_for_pid(state.target_pid);
        new_hwnds = after_hwnds
            .into_iter()
            .filter(|hwnd| !state.before_hwnds.contains(hwnd))
            .collect();

        if !new_hwnds.is_empty() {
            break;
        }
        sleep(Duration::from_millis(50));
    }

    if new_hwnds.is_empty() {
        return Response {
            id: Some(req.id),
            status: "err".to_string(),
            result: None,
            error: Some("Failed to detect newly created window HWND within timeout.".to_string()),
        };
    }

    // 新規生成された HWND に対して位置・サイズを適用
    for &hwnd_val in &new_hwnds {
        let hwnd = HWND(hwnd_val as *mut c_void);
        unsafe {
            let _ = SetWindowPos(
                hwnd,
                None,
                params.x,
                params.y,
                params.width,
                params.height,
                SWP_NOZORDER,
            );
        }
    }

    Response {
        id: Some(req.id),
        status: "ok".to_string(),
        result: None,
        error: None,
    }
}
