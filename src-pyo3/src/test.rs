use pyo3::Bound;
use pyo3::prelude::*;
use pyo3::types::PySet;

#[pyfunction]
pub fn test_connection(py: Python<'_>, op: &Bound<'_, PyAny>) -> PyResult<String> {
    println!("chek stdout from rust");

    let report_type = PySet::new(py, &["INFO"])?;
    op.call_method1(
        "report",
        (report_type, "this is the infomation print from rust"),
    )?;

    let bpy = py.import("bpy")?;
    println!("bpy module retrieval complete.: {:?}", bpy);

    Ok("successfully integrated with Rust.".to_string())
}
