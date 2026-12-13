"""Pre-index corpus quality gate."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True, slots=True)
class LintIssue:
    path: str
    kind: str
    message: str

    def to_dict(self):
        return {"path": self.path, "kind": self.kind, "message": self.message}


@dataclass(frozen=True, slots=True)
class CorpusReport:
    files_checked: int
    issues: tuple[LintIssue, ...]

    @property
    def ok(self):
        return not self.issues

    def to_dict(self):
        return {
            "ok": self.ok,
            "files_checked": self.files_checked,
            "issues": [i.to_dict() for i in self.issues],
        }


def _frontmatter(text):
    if not text.startswith("---"):
        return None, None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, "unterminated frontmatter"
    try:
        data = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        return None, f"invalid YAML frontmatter: {exc}"
    return data, None


def lint_file(path, max_bytes=5_000_000):
    issues = []
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError as exc:
        return [LintIssue(str(p), "read_error", str(exc))]
    if len(raw) > max_bytes:
        issues.append(LintIssue(str(p), "oversized", f"file is {len(raw)} bytes (max {max_bytes})"))
    if b"\x00" in raw:
        issues.append(LintIssue(str(p), "binary", "file contains NUL bytes"))
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        issues.append(LintIssue(str(p), "encoding", str(exc)))
        return issues
    if not text.strip():
        issues.append(LintIssue(str(p), "empty", "document is empty"))
        return issues
    data, error = _frontmatter(text)
    if error:
        issues.append(LintIssue(str(p), "bad_yaml", error))
    elif data is not None and not isinstance(data, dict):
        issues.append(LintIssue(str(p), "bad_yaml", "frontmatter must be a mapping"))
    if "\ufffd" in text:
        issues.append(
            LintIssue(str(p), "encoding", "replacement characters suggest decoding problems")
        )
    return issues


def lint_corpus(root, max_bytes=5_000_000, extensions=(".md", ".txt", ".jsonl", ".json")):
    base = Path(root)
    files = (
        [base]
        if base.is_file()
        else sorted(p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in extensions)
    )
    issues = []
    for path in files:
        issues.extend(lint_file(path, max_bytes=max_bytes))
    return CorpusReport(len(files), tuple(issues))
