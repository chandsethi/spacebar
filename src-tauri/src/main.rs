// Spacebar desktop app: a window around ../index.html that keeps the workspace in
// a JSON file (Documents/Spacebar/spacebar.json by default, or the path in the
// SPACEBAR_DATA environment variable) instead of the browser's storage.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde::Serialize;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::UNIX_EPOCH;
use tauri::{Manager, State};

struct Store {
    path: PathBuf,
    lock: Mutex<()>,
}

#[derive(Serialize)]
struct Info {
    app: &'static str,
    name: String,
    path: String,
    mtime: Option<String>,
    exists: bool,
    data: Option<String>,
}

#[derive(Serialize)]
struct Written {
    ok: bool,
    mtime: Option<String>,
}

fn mtime(p: &Path) -> Option<String> {
    let t = fs::metadata(p).ok()?.modified().ok()?;
    Some(t.duration_since(UNIX_EPOCH).ok()?.as_nanos().to_string())
}

fn info(s: &Store, data: Option<String>) -> Info {
    let m = mtime(&s.path);
    Info {
        app: "spacebar",
        name: s.path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default(),
        path: s.path.to_string_lossy().into_owned(),
        exists: m.is_some(),
        mtime: m,
        data,
    }
}

#[tauri::command]
fn meta(store: State<Store>) -> Info {
    let _g = store.lock.lock().unwrap();
    info(&store, None)
}

#[tauri::command]
fn read_data(store: State<Store>) -> Result<Info, String> {
    let _g = store.lock.lock().unwrap();
    let data = match fs::read(&store.path) {
        Ok(b) => Some(String::from_utf8_lossy(&b).into_owned()),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
        Err(e) => return Err(e.to_string()),
    };
    Ok(info(&store, data))
}

/// Writes the workspace. `base` is the file's mtime when the page last read it;
/// if the file has changed since (Claude, an editor), nothing is written and the
/// page is told, so it can show the newer version instead of overwriting it.
#[tauri::command]
fn write_data(store: State<Store>, body: String, base: Option<String>) -> Result<Written, String> {
    match serde_json::from_str::<serde_json::Value>(&body) {
        Ok(v) if v.is_object() => {}
        _ => return Err("not a workspace JSON object".into()),
    }
    let _g = store.lock.lock().unwrap();
    let now = mtime(&store.path);
    if base.is_some() && now.is_some() && base != now {
        return Ok(Written { ok: false, mtime: now });
    }
    let dir = store.path.parent().ok_or("bad path")?;
    fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    let tmp = dir.join(".spacebar.json.tmp");
    let res = (|| -> std::io::Result<()> {
        let mut f = fs::File::create(&tmp)?;
        f.write_all(body.as_bytes())?;
        f.sync_all()?;
        fs::rename(&tmp, &store.path)
    })();
    if let Err(e) = res {
        let _ = fs::remove_file(&tmp);
        return Err(e.to_string());
    }
    Ok(Written { ok: true, mtime: mtime(&store.path) })
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let path = match std::env::var_os("SPACEBAR_DATA") {
                Some(p) => PathBuf::from(p),
                None => app.path().document_dir()?.join("Spacebar").join("spacebar.json"),
            };
            if let Some(dir) = path.parent() {
                let _ = fs::create_dir_all(dir);
            }
            app.manage(Store { path, lock: Mutex::new(()) });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![meta, read_data, write_data])
        .run(tauri::generate_context!())
        .expect("error while running Spacebar");
}
