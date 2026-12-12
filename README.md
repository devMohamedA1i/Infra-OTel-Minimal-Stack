# infra-otel-minimal-stack

Drop-in local observability stack wiring OpenTelemetry Collector, Jaeger, Prometheus, and Grafana.

Built in Python for DevOps, application security, and backend infrastructure—container-ready, auditable, and tested offline.

## Problem

Telemetry standards are tedious to wire locally. This minimal stack gives an app OTLP traces/metrics with discoverable UIs and a validator for the wiring.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate the stack:

```bash
infra-otel-minimal-stack --fail-on-findings
```

3. Run it:

```bash
docker compose up -d
```

Jaeger is on `http://localhost:16686`, Prometheus on `http://localhost:9090`, Grafana on `http://localhost:3000` (admin/admin for local use only).

## Architecture

The collector receives OTLP gRPC (4317) and HTTP (4318), exports traces to Jaeger and metrics to Prometheus. Grafana is provisioned for local exploration. The app service sets `OTEL_EXPORTER_OTLP_ENDPOINT`.

## Usage

```python
from infra_otel_minimal_stack import validate_stack

print(validate_stack("docker-compose.yml", "collector-config.yaml", "prometheus.yaml"))
```

CLI flags: `--compose`, `--collector`, `--prometheus`, `--format {text,json}`, and `--fail-on-findings`.

## License

Apache-2.0. See [LICENSE](LICENSE).
