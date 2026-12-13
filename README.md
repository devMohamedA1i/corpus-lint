# rag-corpus-lint

Pre-index quality gate catching empty docs, encoding errors, oversized blobs, binary content, and bad YAML frontmatter.
A Python package for RAG pipelines and local search that runs locally, with a test suite designed to pass completely offline.

## Problem

Indexing garbage wastes embedding spend and pollutes results. This linter rejects empty, oversized, binary, mis-encoded, and malformed-frontmatter documents before indexing.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Lint a corpus:

```bash
rag-corpus-lint ./docs --max-bytes 5000000 --fail-on-issues
```

3. Emit JSON:

```bash
rag-corpus-lint ./docs --format json > lint-report.json
```

## Architecture

Files are checked for size, NUL bytes, UTF-8 decoding, replacement characters, emptiness, and YAML frontmatter validity (mapping-shaped when present).

## Usage

```python
from rag_corpus_lint import lint_corpus

report = lint_corpus("./docs")
print(report.ok, len(report.issues))
```

CLI flags: positional `root`, `--max-bytes`, `--format {text,json}`, and `--fail-on-issues`.

## License

Apache-2.0. See [LICENSE](LICENSE).
