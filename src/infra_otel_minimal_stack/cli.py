"""CLI for infra-otel-minimal-stack."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import validate_stack


def build_parser():
    p = argparse.ArgumentParser(
        prog="infra-otel-minimal-stack",
        description="Validate a local OpenTelemetry Collector/Jaeger/Prometheus/Grafana stack.",
    )
    p.add_argument("--compose", type=Path, default=Path("docker-compose.yml"))
    p.add_argument("--collector", type=Path, default=Path("collector-config.yaml"))
    p.add_argument("--prometheus", type=Path, default=Path("prometheus.yaml"))
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-findings", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        findings = validate_stack(args.compose, args.collector, args.prometheus)
        if args.format == "json":
            print(json.dumps([f.to_dict() for f in findings], indent=2))
        else:
            for finding in findings:
                print(f"{finding.rule}: {finding.message}")
            print(f"findings: {len(findings)}")
        return 1 if args.fail_on_findings and findings else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
