import pytest

from cheeku_infinity.workspaces.edgepilot import Upstream, generate_config


def test_proxy_config_generation():
    config = generate_config("example.com", [Upstream("127.0.0.1", 8080)])
    assert "server_name example.com;" in config
    assert "proxy_pass http://app_backend;" in config


@pytest.mark.parametrize(
    "args",
    [
        ("bad\ninclude /etc/passwd", [Upstream("localhost")], 80, "10m"),
        ("example.com", [], 80, "10m"),
        ("example.com", [Upstream("localhost", 70000)], 80, "10m"),
        ("example.com", [Upstream("localhost")], 0, "10m"),
        ("example.com", [Upstream("localhost")], 80, "bad;"),
    ],
)
def test_proxy_config_rejects_invalid_input(args):
    with pytest.raises(ValueError):
        generate_config(*args)
