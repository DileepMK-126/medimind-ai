"""
MediMind AI - Groq Hybrid Assistant Integration
"""

from __future__ import annotations

from typing import Any, Dict, Generator, List, Optional

from huggingface_hub import InferenceClient


class GroqAssistant:
    """Lightweight wrapper around Hugging Face's Groq provider chat completion."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: float = 60.0
    ):
        self.model = model
        self.client = InferenceClient(
            provider="groq",
            token=api_key,
            timeout=timeout
        )

    def _build_messages(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        system_prompt = (
            "You are MediMind, a professional hybrid medical AI assistant. "
            "Answer general and medical questions with a clear, evidence-based, and empathetic tone. "
            "If the user asks for medical advice, remind them to consult a qualified healthcare professional. "
            "Cite relevant information when available and keep guidance safe and factual."
        )

        messages: List[Dict[str, str]] = []
        if not conversation_history or not any(msg.get("role") == "system" for msg in conversation_history):
            messages.append({"role": "system", "content": system_prompt})

        if conversation_history:
            messages.extend(conversation_history[-10:])

        messages.append({"role": "user", "content": query})
        return messages

    def _extract_text_from_choice(self, choice: Any) -> str:
        if isinstance(choice, dict):
            message = choice.get("message") or {}
            return str(message.get("content", ""))

        message = getattr(choice, "message", None)
        if message is None:
            return ""

        return str(getattr(message, "content", "") or "")

    def _extract_text_from_delta(self, delta: Any) -> str:
        if isinstance(delta, dict):
            return str(delta.get("content", ""))
        return str(getattr(delta, "content", "") or "")

    def chat(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        max_tokens: int = 512,
        temperature: float = 0.7
    ) -> str:
        messages = self._build_messages(query, conversation_history)
        response = self.client.chat_completion(
            messages,
            model=self.model,
            stream=False,
            max_tokens=max_tokens,
            temperature=temperature
        )

        if not getattr(response, "choices", None):
            return ""

        first_choice = response.choices[0]
        return self._extract_text_from_choice(first_choice).strip()

    def stream(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        max_tokens: int = 512,
        temperature: float = 0.7
    ) -> Generator[str, None, None]:
        messages = self._build_messages(query, conversation_history)
        stream_iterable = self.client.chat_completion(
            messages,
            model=self.model,
            stream=True,
            max_tokens=max_tokens,
            temperature=temperature
        )

        for event in stream_iterable:
            choices = getattr(event, "choices", None)
            if not choices:
                continue

            first_choice = choices[0]
            delta = getattr(first_choice, "delta", None)
            if delta is None:
                continue

            chunk = self._extract_text_from_delta(delta)
            if chunk:
                yield chunk
