//! Leptos screens and components.

#![forbid(unsafe_code)]

use leptos::prelude::*;

/// Shows the application in the page body.
pub fn mount() {
    leptos::mount::mount_to_body(App);
}

#[component]
fn App() -> impl IntoView {
    view! {
        <main>
            <h1>"Clusterfeed"</h1>
            <p>"Feeding, pumping, and diaper tracker for two caregivers."</p>
        </main>
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn package_compiles_and_runs_tests() {
        assert_eq!(env!("CARGO_PKG_NAME"), "tracker-ui");
    }
}
