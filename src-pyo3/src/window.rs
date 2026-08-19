// src-rust/src/window.rs

use pyo3::prelude::*;
use windows::Win32::Foundation::{HWND, LPARAM};
use windows::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetWindowThreadProcessId, IsWindowVisible, SWP_NOZORDER, SetWindowPos,
};
use windows::core::BOOL;

fn get_hwnds_for_pid(target_pid: u32) -> Vec<isize> {
    struct EnumData {
        target_pid: u32,
        hwnds: Vec<isize>,
    }

    unsafe extern "system" fn enum_windows_proc(hwnd: HWND, lparam: LPARAM) -> BOOL {
        unsafe {
            let data = &mut *(lparam.0 as *mut EnumData);
            let mut process_id: u32 = 0;
            GetWindowThreadProcessId(hwnd, Some(&mut process_id));

            if process_id == data.target_pid && IsWindowVisible(hwnd).as_bool() {
                data.hwnds.push(hwnd.0 as isize);
            }
        }
        BOOL::from(true)
    }

    let mut data = EnumData {
        target_pid,
        hwnds: Vec::new(),
    };

    unsafe {
        let _ = EnumWindows(
            Some(enum_windows_proc),
            LPARAM(&mut data as *mut _ as isize),
        );
    }

    data.hwnds
}

#[pyfunction]
pub fn get_window_handles(target_pid: u32) -> PyResult<Vec<isize>> {
    Ok(get_hwnds_for_pid(target_pid))
}

#[pyfunction]
pub fn adjust_new_window(
    target_pid: u32,
    before_hwnds: Vec<isize>,
    x: i32,
    y: i32,
    w: i32,
    h: i32,
) -> PyResult<bool> {
    let current_hwnds = get_hwnds_for_pid(target_pid);

    let new_hwnd_val = current_hwnds
        .into_iter()
        .find(|handle| !before_hwnds.contains(handle));

    match new_hwnd_val {
        Some(hwnd_val) => {
            let hwnd = HWND(hwnd_val as *mut _);
            unsafe {
                let _ = SetWindowPos(hwnd, None, x, y, w, h, SWP_NOZORDER);
            }
            Ok(true)
        }
        None => Ok(false),
    }
}
