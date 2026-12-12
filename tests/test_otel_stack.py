from pathlib import Path

from infra_otel_minimal_stack import validate_stack
from infra_otel_minimal_stack.cli import main

ROOT = Path(__file__).parents[1]


def test_bundled_stack_valid():
    findings = validate_stack(
        ROOT / "docker-compose.yml", ROOT / "collector-config.yaml", ROOT / "prometheus.yaml"
    )
    assert findings == []


def test_missing_service_flagged(tmp_path):
    compose = tmp_path / "docker-compose.yml"
    compose.write_text("services:\n  app:\n    build: .\n")
    rules = {f.rule for f in validate_stack(compose)}
    assert "missing_service" in rules


def test_cli(tmp_path, capsys):
    assert (
        main(
            [
                "--compose",
                str(ROOT / "docker-compose.yml"),
                "--collector",
                str(ROOT / "collector-config.yaml"),
                "--prometheus",
                str(ROOT / "prometheus.yaml"),
                "--fail-on-findings",
            ]
        )
        == 0
    )
    assert "findings: 0" in capsys.readouterr().out
