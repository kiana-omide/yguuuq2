"""API-key header adapter for the configured EMAD/PasarGuard panel.

The header name is configurable in code but is not considered verified for the
user's deployed EMAD instance until its live OpenAPI/auth implementation is checked.
Do not treat a successful local/mock test as proof of production compatibility.
"""
from __future__ import annotations


class ApiKeyAuth:
    header_name = "X-Api-Key"

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("API key is empty")
        self._api_key = api_key

    def headers(self) -> dict[str, str]:
        return {self.header_name: self._api_key}

    def __repr__(self) -> str:  # never leak the key
        return "ApiKeyAuth(<redacted>)"
