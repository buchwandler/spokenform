---
schema_version: 2
object_type: release_entry
versioning:
  schema_version: 1
  revision: 1
entry_id: entry-0001
release_version: v0.4.7
kind: fixed
summary:
  Fixed English ID spelling, possessive handling and I.D. card recognition;
  requires abbr2words 0.2.17
status: accepted
audience: null
scopes: []
source_refs:
  - tl:task-0089
paths:
  - pyproject.toml
  - spokenform/recognizers/sequences.py
  - tests/test_en_abbreviation_regressions.py
  - tests/test_sequences.py
  - tests/test_false_positive_safety.py
  - tests/test_structured_candidate_parity.py
  - tests/test_packaging.py
  - README.md
  - docs/migration-kokorog2p.md
  - docs/release-checklist.md
issues: []
prs: []
sources: []
contributors: []
breaking: false
internal: false
order: 1
---
