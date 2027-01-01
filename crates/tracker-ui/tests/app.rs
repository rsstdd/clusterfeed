//! Runs in a headless browser, because the page needs a real document.

#![cfg(target_arch = "wasm32")]

use leptos::prelude::document;
use wasm_bindgen_test::{wasm_bindgen_test, wasm_bindgen_test_configure};

wasm_bindgen_test_configure!(run_in_browser);

#[wasm_bindgen_test]
fn mount_shows_the_application_name() {
    tracker_ui::mount();

    let heading = document()
        .query_selector("main h1")
        .ok()
        .flatten()
        .and_then(|element| element.text_content());
    assert_eq!(heading.as_deref(), Some("Clusterfeed"));
}
