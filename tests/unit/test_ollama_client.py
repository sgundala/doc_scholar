from book_rag.llm.client import OllamaChatClient


class _Response:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return {
            "response": "Generated answer",
            "done": True,
        }


class _HttpClientStub:
    def __init__(self) -> None:
        self.last_url = ""
        self.last_headers = {}
        self.last_json = {}

    def post(self, url: str, headers: dict, json: dict, timeout: int):
        self.last_url = url
        self.last_headers = headers
        self.last_json = json
        return _Response()


def test_ollama_client_posts_generate_request():
    http_client = _HttpClientStub()
    client = OllamaChatClient(
        base_url="http://127.0.0.1:11434",
        model="llama3.2",
        http_client=http_client,
    )

    answer = client.generate_answer(
        system_prompt="Use context only.",
        user_prompt="Question and context.",
    )

    assert answer == "Generated answer"
    assert http_client.last_url == "http://127.0.0.1:11434/api/generate"
    assert http_client.last_headers["Content-Type"] == "application/json"
    assert http_client.last_json["model"] == "llama3.2"
    assert http_client.last_json["stream"] is False
