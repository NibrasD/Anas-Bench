# fixtures/screenshots

**No native images are included in this release.** Visual artifacts (invoice scans, stamps, screenshots) are represented by OCR-style *text equivalents* (see `fixtures/invoices/`), and every instance has `artifact_mode: "text_equivalent"`. The runner rejects other artifact modes.

Native image/PDF artifacts are planned (see `docs/research/limitations.md` and the roadmap in `docs/research/experimental-protocol.md`). When added, each image must come with its text equivalent, a hash binding the two, and synthetic content only.
