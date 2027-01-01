//! A portable history is independent of compiler snapshots and visit evidence.
use crate::{COMPILER, LANGUAGE};
use flo_conformance::History;
use flo_core::Model;
use serde_json::{Value, json};

pub fn export_history(model: &Model, history: &History) -> Result<Value, String> {
    history.validate(model)?;
    Ok(json!({"schema":"flo.history/1","compiler":COMPILER,"language":LANGUAGE,"history":history}))
}
pub fn restore_history(model: &Model, data: &Value) -> Result<History, String> {
    let history: History =
        serde_json::from_value(data["history"].clone()).map_err(|e| e.to_string())?;
    if export_history(model, &history)? != *data {
        return Err("incompatible history artifact".into());
    }
    Ok(history)
}
