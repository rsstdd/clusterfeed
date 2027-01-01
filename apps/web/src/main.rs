//! Leptos PWA.

#![forbid(unsafe_code)]

use web_sys::js_sys::Reflect;

fn main() {
    tracker_ui::mount();
    register_service_worker();
}

fn register_service_worker() {
    let Some(navigator) = web_sys::window().map(|window| window.navigator()) else {
        return;
    };
    // Browsers hide this property on insecure addresses, and using it there would panic.
    if Reflect::has(&navigator, &"serviceWorker".into()).unwrap_or(false) {
        // The browser logs a failed registration, and the page works without the worker.
        let _ = navigator.service_worker().register("/sw.js");
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn package_compiles_and_runs_tests() {
        assert_eq!(env!("CARGO_PKG_NAME"), "tracker-web");
    }
}
