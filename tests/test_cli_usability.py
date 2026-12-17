"""CLI usability regression tests."""
from moprix import cli


def test_scan_commands_no_longer_require_permission_flag():
    args = cli.build_parser().parse_args(["quick", "example.com"])
    assert args.command == "quick"
    assert args.target == "example.com"
    assert not hasattr(args, "i_have_permission")


def test_bare_target_defaults_to_quick_scan(monkeypatch, capsys):
    called = {}

    def fake_run(args, host):
        called["command"] = args.command
        called["host"] = host
        return {}

    monkeypatch.setattr(cli, "run", fake_run)
    monkeypatch.setattr(cli.report, "build", lambda host, **sections: {})
    monkeypatch.setattr(cli.report, "to_terminal", lambda data: "report")

    result = cli.main(["example.com"])

    assert result == 0
    assert called == {"command": "quick", "host": "example.com"}
    assert "report" in capsys.readouterr().out
