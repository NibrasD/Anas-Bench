# fixtures/emails

Email artifacts are currently defined inline in the family sources (`data/development/families/ANAS-*.json`, under `environment.emails`) and in the shared world fixture (`fixtures/world/world.json`, background mailbox). This directory is reserved for longer email bodies referenced with `{"@file": "emails/<name>.{lang}.txt"}`. All content must follow the synthetic-data policy in `docs/dataset/data-provenance.md`.
