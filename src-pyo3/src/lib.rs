// src-rust/src/lib.rs

use pyo3::Bound;
use pyo3::prelude::*;

mod test;
mod window;

#[pymodule]
fn my_rust_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(test::test_connection, m)?)?;
    m.add_function(wrap_pyfunction!(window::get_window_handles, m)?)?;
    m.add_function(wrap_pyfunction!(window::adjust_new_window, m)?)?;
    Ok(())
}
