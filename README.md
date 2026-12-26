# Repo Onboarding Map

New to a codebase? Get an interactive map of how a Python project fits together.

- Dependency map: foundations on the left, the code that uses them to the right
- Entry points and most-imported modules
- Suggested reading order (dependencies first)
- Search, light and dark themes
- No dependencies. Your code is read, never run, and nothing is uploaded

## Run it

Needs Python 3.8 or newer.

```bash
python -m repomap /path/to/project
```

This writes `repomap.html` and opens it in your browser. Options: `-o FILE`, `--no-open`.

To install the `repomap` command: `pip install .`

## Test

```bash
python -m unittest discover -s tests -t .
```

## Limitations

Python only. Dynamic imports are not detected, unusual source layouts may miss links, and import cycles make the reading order approximate.

## License

MIT
