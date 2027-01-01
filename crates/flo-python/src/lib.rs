use flo_exchange as exchange;
use pyo3::{exceptions::PyValueError, prelude::*};
use serde_json::Value;
fn parse(s: &str) -> PyResult<Value> {
    serde_json::from_str(s).map_err(|e| PyValueError::new_err(e.to_string()))
}

#[pyclass(frozen)]
struct Compilation {
    migration: Option<Value>,
    visits: Vec<Value>,
    result: Result<flo_core::Model, flo_compiler::Error>,
}
#[pymethods]
impl Compilation {
    #[pyo3(signature=(visits=None))]
    fn export_json(&self, visits: Option<&str>) -> PyResult<String> {
        let m = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let supplied: Option<Vec<Value>> = visits
            .map(|s| serde_json::from_str(s).map_err(|e| PyValueError::new_err(e.to_string())))
            .transpose()?;
        exchange::archive(
            m,
            supplied.as_deref().unwrap_or(&self.visits),
            self.migration.as_ref(),
        )
        .map(|v| v.to_string())
        .map_err(PyValueError::new_err)
    }
    #[pyo3(signature=(view,visits=None))]
    fn project_json(&self, view: &str, visits: Option<&str>) -> PyResult<String> {
        let m = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let supplied: Option<Vec<Value>> = visits
            .map(|s| serde_json::from_str(s).map_err(|e| PyValueError::new_err(e.to_string())))
            .transpose()?;
        let defaults: &[Value] = if view == "measurements" {
            &self.visits
        } else {
            &[]
        };
        exchange::project(m, view, supplied.as_deref().unwrap_or(defaults))
            .map(|v| v.to_string())
            .map_err(PyValueError::new_err)
    }
    fn boundary_json(&self, revision: &str, path: &str) -> Option<String> {
        flo_conformance::boundary(self.result.as_ref().ok()?, revision, path).map(|v| v.to_string())
    }
    #[pyo3(signature=(findings, limit=1000, *, stages=None,run="witness"))]
    fn trace_json(
        &self,
        findings: std::collections::BTreeMap<String, Vec<String>>,
        limit: usize,
        stages: Option<&str>,
        run: &str,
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
        flo_conformance::trace_run(
            model,
            flo_core::RunId::new(run).map_err(PyValueError::new_err)?,
            &streams,
            inputs,
            limit,
        )
        .map(|v| v.to_string())
        .map_err(PyValueError::new_err)
    }
    fn export_history_json(&self, history: &str) -> PyResult<String> {
        let model = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let h = serde_json::from_str(history).map_err(|e| PyValueError::new_err(e.to_string()))?;
        exchange::export_history(model, &h)
            .map(|v| v.to_string())
            .map_err(PyValueError::new_err)
    }
    fn check_history_json(&self, archive: &str, evidence: &str) -> PyResult<String> {
        let model = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let history =
            exchange::restore_history(model, &parse(archive)?).map_err(PyValueError::new_err)?;
        let records: Vec<Value> =
            serde_json::from_str(evidence).map_err(|e| PyValueError::new_err(e.to_string()))?;
        let findings = flo_conformance::check_history(model, &history, &records)
            .map_err(PyValueError::new_err)?;
        Ok(serde_json::Value::Array(findings).to_string())
    }
    fn check_json(&self, evidence: &str) -> PyResult<String> {
        use pyo3::exceptions::PyValueError;
        let model = self
            .result
            .as_ref()
            .map_err(|e| PyValueError::new_err(e.code))?;
        let data =
            serde_json::from_str(evidence).map_err(|e| PyValueError::new_err(e.to_string()))?;
        flo_conformance::check(model, data)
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
        migration: None,
        visits: vec![],
        result: flo_compiler::compile(file, source),
    }
}
#[pyfunction]
fn compile_revision(source: &str, file: &str, revision: &str) -> Compilation {
    Compilation {
        migration: None,
        visits: vec![],
        result: flo_compiler::compile_revision(file, source, revision),
    }
}
#[pyfunction]
fn restore_json(snapshot: &str) -> PyResult<Compilation> {
    let restored = exchange::restore(&parse(snapshot)?).map_err(PyValueError::new_err)?;
    Ok(Compilation {
        result: Ok(restored.model),
        migration: restored.migration,
        visits: restored.visits,
    })
}
#[pyfunction]
#[pyo3(signature=(source,file,release,revision,contexts=None))]
fn migrate_json(
    source: &str,
    file: &str,
    release: &str,
    revision: &str,
    contexts: Option<&str>,
) -> PyResult<String> {
    flo_exchange::migration::migrate(
        file,
        source,
        release,
        revision,
        &parse(contexts.unwrap_or("{}"))?,
    )
    .map(|v| v.to_string())
    .map_err(PyValueError::new_err)
}
#[pymodule]
fn _flo_s1(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(restore_json, m)?)?;
    m.add_function(wrap_pyfunction!(migrate_json, m)?)?;
    m.add_class::<Compilation>()?;
    m.add_function(wrap_pyfunction!(compile_revision, m)?)?;
    m.add_function(wrap_pyfunction!(compile, m)?)
}
