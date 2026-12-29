//! The `cadstrike` desktop binary: launches CADStrike via [`solidcraft::run`].

#![cfg_attr(all(target_os = "windows", not(debug_assertions)), windows_subsystem = "windows")]

fn main() -> eframe::Result {
    solidcraft::run()
}
