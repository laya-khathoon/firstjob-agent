import resume_parser


def test_environment_key_is_returned(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "env-key")
    assert resume_parser.get_api_key() == "env-key"


def test_no_key_anywhere_gives_none(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert resume_parser.get_api_key() is None


def test_no_client_without_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert resume_parser.get_client() is None
    assert resume_parser.ask_gemini("hello") is None
