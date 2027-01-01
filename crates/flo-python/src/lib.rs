use pyo3::prelude::*;

#[pyclass(frozen)]
struct Compilation {
    result: Result<flo_core::Model, flo_compiler::Error>,
}
#[pymethods]
impl Compilation {
    fn boundary_json(&self, revision: &str, path: &str) -> Option<String> {
        flo_compiler::boundary(self.result.as_ref().ok()?, revision, path).map(|v| v.to_string())
    }
    #[pyo3(signature=(findings, limit=1000, *, stages=None))]
    fn trace_json(
        &self,
        findings: std::collections::BTreeMap<String, Vec<String>>,
        limit: usize,
        stages: Option<&str>,
    ) -> PyResult<String> {
        use pyo3::exceptions::PyValueError;
        let model = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let streams: Vec<_> = findings
            .iter()
            .map(|(k, v)| (k.as_str(), v.iter().map(String::as_str).collect()))
            .collect();
        let inputs = serde_json::from_str(stages.unwrap_or("{}"))
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        flo_compiler::trace_collections(model, &streams, inputs, limit)
            .map(|v| v.to_string())
            .map_err(PyValueError::new_err)
    }
    fn control_json(&self) -> Option<String> {
        self.result
            .as_ref()
            .ok()
            .map(|m| flo_compiler::control_plan(m).to_string())
    }
    fn observation(&self) -> String {
        flo_compiler::observe(&self.result).to_string()
    }
    #[getter]
    fn file(&self) -> &str {
        match &self.result {
            Ok(m) => &m.file,
            Err(e) => &e.file,
        }
    }
    #[getter]
    fn error_span(&self) -> Option<([usize; 2], [usize; 2])> {
        self.result
            .as_ref()
            .err()
            .map(|e| (e.primary.start, e.primary.end))
    }
}
#[pyfunction]
fn compile(source: &str, file: &str) -> Compilation {
    Compilation {
        result: flo_compiler::compile(file, source),
    }
}
#[pyfunction]
fn compile_revision(source: &str, file: &str, revision: &str) -> Compilation {
    Compilation {
        result: flo_compiler::compile_revision(file, source, revision),
    }
}
#[pymodule]
fn _flo_s1(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Compilation>()?;
    m.add_function(wrap_pyfunction!(compile_revision, m)?)?;
    m.add_function(wrap_pyfunction!(compile, m)?)
}
