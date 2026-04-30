from backend.utils.redaction import redact_mapping, redact_text


def test_redact_text_hides_sensitive_phrases():
    assert redact_text("type my password hunter2") == "[REDACTED sensitive text]"
    assert redact_text("my API key is sk-abc123456789") == "[REDACTED sensitive text]"


def test_redact_text_masks_secret_values_and_truncates():
    text = "token sk-abcdefghijklmnopqrstuvwxyz1234567890 should not leak"
    redacted = redact_text(text, max_chars=50)
    assert "sk-" not in redacted
    assert "[REDACTED secret]" in redacted
    assert len(redacted) <= 50


def test_redact_mapping_applies_to_values():
    data = redact_mapping({"query": "password is secret", "safe": "hello"})
    assert data["query"] == "[REDACTED sensitive text]"
    assert data["safe"] == "hello"
