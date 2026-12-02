from unittest.mock import Mock

import orjson
import pandas as pd
import pytest
from typer.testing import CliRunner

import src.cli as cli_module


@pytest.mark.parametrize("command", ["batch", "batch-dir", "batch-csv"])
@pytest.mark.parametrize("destination", [None, ".", "./", "custom", "absolute"])
def test_output_directory(tmp_path, monkeypatch, command, destination):
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "inputs" / "data"
    input_dir.mkdir(parents=True)
    input_file = input_dir / "input.json"
    input_file.write_bytes(orjson.dumps({
        "@id": "example",
        "performance_measure_report": {},
        "comparator_measure_report": {},
    }))

    monkeypatch.setattr(cli_module.startup, "startup", lambda **kwargs: None)
    monkeypatch.setattr(cli_module.startup, "practitioner_role", pd.DataFrame({
        "PractitionerRole.identifier": ["123"]
    }), raising=False)
    monkeypatch.setattr(cli_module.context, "from_req", lambda data: None)
    monkeypatch.setattr(cli_module.context, "from_global", lambda subject: None)
    monkeypatch.setattr(cli_module.context, "performance_month", "2025-01-01", raising=False)
    monkeypatch.setattr(cli_module, "pipeline", lambda: {})
    monkeypatch.setattr(cli_module, "add_response", lambda response: None)
    monkeypatch.setattr(cli_module, "add_candidates", lambda response: None)
    monkeypatch.setattr(cli_module, "analyse_responses", lambda: None)
    analyse_candidates = Mock()
    monkeypatch.setattr(cli_module, "analyse_candidates", analyse_candidates)
    monkeypatch.setattr(cli_module.logger, "at_least", lambda level: True, raising=False)

    cli_command = "batch" if command == "batch-dir" else command
    args = [cli_command, str(input_file if command == "batch" else input_dir)]
    if destination is None:
        parent = input_dir.parent if command == "batch-csv" else input_dir
    else:
        output = tmp_path / "absolute" if destination == "absolute" else destination
        args += ["--output", str(output)]
        parent = tmp_path / output

    result = CliRunner().invoke(cli_module.cli, args)

    assert result.exit_code == 0, result.exception
    messages = parent / "messages"
    assert len(list(messages.glob("*.json"))) == 1
    assert analyse_candidates.call_args.args[0].resolve() == (messages / "candidates.csv").resolve()


@pytest.mark.parametrize("command", ["batch", "batch-csv"])
def test_stats_only_does_not_create_output_directory(tmp_path, monkeypatch, command):
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "inputs"
    input_dir.mkdir()
    input_file = input_dir / "input.json"
    input_file.write_bytes(orjson.dumps({
        "@id": "example",
        "performance_measure_report": {},
        "comparator_measure_report": {},
    }))
    monkeypatch.setattr(cli_module.startup, "startup", lambda **kwargs: None)
    monkeypatch.setattr(cli_module.startup, "practitioner_role", pd.DataFrame({
        "PractitionerRole.identifier": ["123"]
    }), raising=False)
    monkeypatch.setattr(cli_module.context, "from_req", lambda data: None)
    monkeypatch.setattr(cli_module.context, "from_global", lambda subject: None)
    monkeypatch.setattr(cli_module.context, "performance_month", "2025-01-01", raising=False)
    monkeypatch.setattr(cli_module, "pipeline", lambda: {})
    monkeypatch.setattr(cli_module, "add_response", lambda response: None)
    monkeypatch.setattr(cli_module, "analyse_responses", lambda: None)
    analyse_candidates = Mock()
    monkeypatch.setattr(cli_module, "analyse_candidates", analyse_candidates)

    result = CliRunner().invoke(cli_module.cli, [
        command, str(input_file if command == "batch" else input_dir),
        "--output", "custom", "--stats-only",
    ])

    assert result.exit_code == 0, result.exception
    assert not (tmp_path / "custom").exists()
    analyse_candidates.assert_not_called()