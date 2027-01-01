//! Standalone, read-only migration utility. Never overwrites the source.
use std::{env, fs, process::ExitCode};
fn run() -> Result<bool, String> {
    let args = env::args().skip(1).collect::<Vec<_>>();
    if !(3..=4).contains(&args.len()) {
        return Err("usage: flo-migrate 0.5 REVISION SOURCE [CONTEXTS.json]".into());
    }
    let read = |file: &str| fs::read_to_string(file).map_err(|e| format!("{file}: {e}"));
    let contexts = match args.get(3) {
        Some(file) => serde_json::from_str(&read(file)?).map_err(|e| e.to_string())?,
        None => serde_json::json!({}),
    };
    let result = flo_exchange::migration::migrate(
        &args[2],
        &read(&args[2])?,
        &args[0],
        &args[1],
        &contexts,
    )?;
    println!("{result:#}");
    Ok(result["snapshot"].is_object())
}
fn main() -> ExitCode {
    match run() {
        Ok(true) => ExitCode::SUCCESS,
        Ok(false) => ExitCode::from(2),
        Err(e) => {
            eprintln!("{e}");
            ExitCode::FAILURE
        }
    }
}
