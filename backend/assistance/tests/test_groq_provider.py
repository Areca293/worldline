import json
from unittest.mock import patch

import pytest

from assistance import providers
from assistance.providers import configuration
from assistance.providers.errors import AssistanceError
from assistance.services import capabilities

EVIDENCE = [{"id": 1, "text": "The original fixture describes a trial."}]


@pytest.fixture
def groq(settings):
    settings.AI_ENABLED = True
    settings.AI_MODEL_PROVIDER = "groq"
    settings.GROQ_API_KEY = "synthetic-groq-key"
    settings.GROQ_MODEL = "openai/gpt-oss-120b"
    settings.GROQ_TIMEOUT_SECONDS = 30
    settings.AI_MAX_OUTPUT_TOKENS = 1200
    settings.BRAVE_SEARCH_API_KEY = "synthetic-brave-key"
    return settings


def test_groq_routes_to_official_endpoint_and_validates_cited_answer(groq):
    answer = {
        "evidence_sufficient": True,
        "paragraphs": [{"text": "The source describes a trial.", "source_ids": [1]}],
        "limitations": "Only the supplied excerpt was available.",
    }
    response = {
        "choices": [
            {
                "message": {"role": "assistant", "content": json.dumps(answer)},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 25, "completion_tokens": 14},
    }
    assert capabilities() == {"web_search": True, "answers": True, "reading_help": True}
    with patch("assistance.providers.transport.request_json", return_value=response) as request:
        assert providers.generate("answer", "What did the source describe?", EVIDENCE) == (
            answer,
            {"input_tokens": 25, "output_tokens": 14},
        )
        response["choices"][0]["message"]["content"] = json.dumps(
            {**answer, "paragraphs": [{"text": "A claim.", "source_ids": [2]}]}
        )
        with pytest.raises(AssistanceError) as error:
            providers.generate("answer", "What did the source describe?", EVIDENCE)
        assert error.value.code == "invalid_answer"
    (method, endpoint, headers, body), options = request.call_args_list[0]
    assert (method, endpoint) == ("POST", "https://api.groq.com/openai/v1/chat/completions")
    assert headers["Authorization"] == "Bearer synthetic-groq-key"
    assert options == {"timeout_seconds": 30}
    assert body["model"] == groq.GROQ_MODEL
    assert body["max_completion_tokens"] == 1200 and "max_tokens" not in body
    assert body["reasoning_effort"] == "low" and body["include_reasoning"] is False
    assert body["stream"] is False
    assert body["response_format"]["json_schema"]["strict"] is True


@pytest.mark.parametrize("field", ["GROQ_API_KEY", "GROQ_MODEL"])
def test_missing_groq_configuration_does_not_dispatch(groq, field):
    setattr(groq, field, "")
    assert not configuration.model_configured()
    assert capabilities() == {"web_search": True, "answers": False, "reading_help": False}
    with patch("assistance.providers.transport.request_json") as request:
        with pytest.raises(AssistanceError) as error:
            providers.generate("summarize", "", EVIDENCE)
        assert error.value.code == "not_configured"
        request.assert_not_called()
