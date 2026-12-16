# Matrix Core

Local, dependency-free generator for a Codex skill. Requires Python 3.10+. It does not install dependencies, use credentials, run generated instructions, or make network requests.

```sh
python matrix_core.py validate example.json
mkdir -p .agents/skills
python matrix_core.py init example.json --output-dir .agents/skills
python -m unittest -v
```

Use an existing directory for the explicit output path. The tool creates a new subfolder and refuses to overwrite an existing one. The JSON accepts exactly three text fields: a lowercase slug `name`, one-line `description`, and Markdown `instructions`. Use manifests you trust and inspect generated instructions before activation. Validation checks structure, not instruction safety. The included skill turns pasted meeting notes into decisions, questions and next steps without tools.

In Codex, select or mention the generated skill and provide sample notes. If it does not appear immediately, reopen the session. CLI tests validate the generated file; actual Codex discovery and execution are not covered by the test suite.

Licensed under [MIT](LICENSE).
