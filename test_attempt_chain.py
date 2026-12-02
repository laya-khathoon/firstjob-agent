from unittest.mock import Mock

import resume_parser


def _client(side_effect):
    client = Mock()
    client.models.generate_content.side_effect = side_effect
    return client


def test_first_working_model_answers_and_is_remembered():
    reply = Mock(text="hi")
    errors = []
    text = resume_parser._attempt_chain(_client([reply]), ["m1", "m2"], "p", None, errors)
    assert text == "hi"
    assert resume_parser.WORKING_MODEL == "m1"
    assert errors == []


def test_quota_error_moves_on_to_the_next_model():
    errors = []
    client = _client([Exception("429 RESOURCE_EXHAUSTED"), Mock(text="ok")])
    text = resume_parser._attempt_chain(client, ["m1", "m2"], "p", None, errors)
    assert text == "ok"
    assert errors and errors[0].startswith("m1:")


def test_all_models_failing_returns_none_with_errors():
    errors = []
    client = _client(Exception("404 NOT_FOUND"))
    assert resume_parser._attempt_chain(client, ["m1", "m2"], "p", None, errors) is None
    assert len(errors) == 2
