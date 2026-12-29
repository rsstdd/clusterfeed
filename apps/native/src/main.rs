//! Tauri application for Windows, macOS, and iOS.

#![deny(unsafe_code)]

fn main() {}

#[cfg(test)]
mod tests {
    #[test]
    fn package_compiles_and_runs_tests() {
        assert_eq!(env!("CARGO_PKG_NAME"), "tracker-native");
    }
}
