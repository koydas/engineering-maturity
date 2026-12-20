# Repository guidance

- Keep collection read-only; never execute audited repositories or send their content to a model by default.
- Keep system and signal independent. Missing evidence is unknown, not failure. Preserve score bounds, coverage, revision and profile identity.
- Add tests for changed rules and report formats, including missing/incomplete evidence and offline replay.
- Assess documentation impact before every change and update affected docs in the same change. Record significant trade-offs as ADRs.
- Run `python -m unittest discover -s tests -v` before submitting changes.
