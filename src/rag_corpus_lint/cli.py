"""CLI for rag-corpus-lint."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import lint_corpus


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-corpus-lint", description="Lint a corpus before indexing."
    )
    p.add_argument("root", type=Path)
    p.add_argument("--max-bytes", type=int, default=5_000_000)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-issues", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = lint_corpus(args.root, max_bytes=args.max_bytes)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(f"files={report.files_checked} ok={report.ok} issues={len(report.issues)}")
            for issue in report.issues:
                print(f"{issue.path}: {issue.kind}: {issue.message}")
        return 1 if args.fail_on_issues and not report.ok else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
