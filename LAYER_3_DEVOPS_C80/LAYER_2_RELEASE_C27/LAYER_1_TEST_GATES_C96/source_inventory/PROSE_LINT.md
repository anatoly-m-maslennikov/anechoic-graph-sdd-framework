# Check prose and terminology

Static runs this advisory check on changed first-party text.
Its default range includes the last commit and local changes.
Use `--base` to select a different Git baseline:

```sh
PYTHONPATH=LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27 \
  uv run --locked --project LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine \
  python -B -m LAYER_1_TEST_GATES_C96.source_inventory.prose_lint --base HEAD
```

Use the engine Python environment and the installed frontend packages.
Pass `--all --json /path/to/prose.json` for a complete audit.
The output groups installed mirrors, archives, and tests separately.
The command returns 0 for no findings, 1 for findings, and 2 for a scan error.
Static treats findings as warnings under `test_gates.toml`.

The scanner reads English prose from Markdown and plain text.
It also reads Python docstrings, source comments in supported languages,
and literal HTML and Svelte UI text and accessibility labels.

It excludes code fences, inline code, link destinations, quoted text,
generated state, and vendored fixtures. It cannot resolve dynamic UI strings.

The upstream checks are heuristics. Anechoic also flags prose paragraphs
longer than 300 characters. Review each warning in context.
The terminology list maps observed spellings to names with Spec references.
Add a rule only when the source supports that mapping.
