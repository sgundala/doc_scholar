from __future__ import annotations

from dataclasses import dataclass

import httpx


class OllamaChatClient:
    def __init__(
        self,
        base_url: str,
        model: str,
        http_client: httpx.Client | None = None,
        timeout: int = 60,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._http_client = http_client or httpx.Client()
        self._timeout = timeout

    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:
        response = self._http_client.post(
            f"{self._base_url}/api/generate",
            headers={
                "Content-Type": "application/json",
            },
            json={
                "model": self._model,
                "prompt": f"{system_prompt}\n\n{user_prompt}",
                "stream": False,
            },
            timeout=self._timeout,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["response"].strip()


class GroqChatClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        http_client: httpx.Client | None = None,
        timeout: int = 30,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._http_client = http_client or httpx.Client()
        self._timeout = timeout

    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:
        response = self._http_client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=self._timeout,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"].strip()


@dataclass(slots=True)
class ExtractiveChatClient:
    fallback_message: str = "No relevant context found."

    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:  # noqa: ARG002
        marker = "Context:\n"
        if marker not in user_prompt:
            return self.fallback_message
        context = user_prompt.split(marker, maxsplit=1)[1].strip()
        if not context or context == "No context available.":
            return self.fallback_message
        first_block = context.split("\n\n", maxsplit=1)[0]
        lines = [line for line in first_block.splitlines() if not line.startswith("[chunk_id=")]
        answer = " ".join(lines).strip()
        return answer or self.fallback_message
