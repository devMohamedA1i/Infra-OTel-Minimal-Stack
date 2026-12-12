"""Validate a minimal local OpenTelemetry stack."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    message: str

    def to_dict(self):
        return {"rule": self.rule, "message": self.message}


def _load_yaml(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def validate_compose(data):
    findings = []
    services = data.get("services") or {}
    required = {
        "otel-collector": ["4317", "4318"],
        "jaeger": ["16686"],
        "prometheus": ["9090"],
        "grafana": ["3000"],
    }
    for service, ports in required.items():
        if service not in services:
            findings.append(Finding("missing_service", f"missing {service} service"))
            continue
        published = [
            str(p).split(":")[0].strip('"') for p in (services[service].get("ports") or [])
        ]
        for port in ports:
            if port not in published:
                findings.append(Finding("missing_port", f"{service} should publish port {port}"))
    app = services.get("app")
    if app is not None:
        env = app.get("environment") or []
        joined = " ".join(
            str(x) for x in (env if isinstance(env, list) else [f"{k}={v}" for k, v in env.items()])
        )
        if "OTEL_EXPORTER_OTLP_ENDPOINT" not in joined:
            findings.append(
                Finding("missing_otel_endpoint", "app should set OTEL_EXPORTER_OTLP_ENDPOINT")
            )
    return findings


def validate_collector(data):
    findings = []
    receivers = (data.get("receivers") or {}).get("otlp") or {}
    protocols = receivers.get("protocols") or {}
    if "grpc" not in protocols:
        findings.append(Finding("missing_grpc_receiver", "OTLP gRPC receiver (4317) is required"))
    if "http" not in protocols:
        findings.append(Finding("missing_http_receiver", "OTLP HTTP receiver (4318) is required"))
    exporters = data.get("exporters") or {}
    if "jaeger" not in exporters and "otlp/jaeger" not in exporters:
        findings.append(Finding("missing_jaeger_exporter", "configure a Jaeger exporter"))
    if "prometheus" not in exporters and "otlp/prometheus" not in exporters:
        findings.append(Finding("missing_prometheus_exporter", "configure a Prometheus exporter"))
    pipelines = (data.get("service") or {}).get("pipelines") or {}
    if not pipelines:
        findings.append(Finding("missing_pipelines", "define service pipelines"))
    return findings


def validate_prometheus(data):
    findings = []
    targets = []
    for job in data.get("scrape_configs") or []:
        for static in job.get("static_configs") or []:
            targets.extend(static.get("targets") or [])
    if not any("4318" in str(t) or "8889" in str(t) or "otel-collector" in str(t) for t in targets):
        findings.append(
            Finding("missing_collector_scrape", "Prometheus should scrape the collector")
        )
    return findings


def validate_stack(compose_path, collector_path=None, prometheus_path=None):
    findings = validate_compose(_load_yaml(compose_path))
    if collector_path and Path(collector_path).exists():
        findings += validate_collector(_load_yaml(collector_path))
    if prometheus_path and Path(prometheus_path).exists():
        findings += validate_prometheus(_load_yaml(prometheus_path))
    return findings
