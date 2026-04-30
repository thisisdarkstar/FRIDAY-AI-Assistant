from unittest import mock

from backend.utils.server_config import (
    get_cors_origins,
    get_flask_debug,
    get_public_base_url,
    get_server_host,
    get_server_port,
)


def test_server_config_defaults_to_localhost():
    with mock.patch.dict("os.environ", {}, clear=True):
        assert get_server_host() == "127.0.0.1"
        assert get_server_port() == 5173
        assert get_public_base_url() == "http://127.0.0.1:5173"
        assert get_cors_origins() == [
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        ]
        assert get_flask_debug() is False


def test_server_config_honors_env_overrides():
    with mock.patch.dict(
        "os.environ",
        {
            "FRIDAY_HOST": "0.0.0.0",
            "FRIDAY_PORT": "6001",
            "FRIDAY_CORS_ORIGINS": "http://example.test,http://localhost:6001",
            "FRIDAY_DEBUG": "1",
        },
        clear=True,
    ):
        assert get_server_host() == "0.0.0.0"
        assert get_server_port() == 6001
        assert get_public_base_url() == "http://127.0.0.1:6001"
        assert get_cors_origins() == ["http://example.test", "http://localhost:6001"]
        assert get_flask_debug() is True


def test_invalid_port_falls_back_to_default():
    with mock.patch.dict("os.environ", {"FRIDAY_PORT": "999999"}, clear=True):
        assert get_server_port() == 5173
