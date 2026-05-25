"""Xiaomi MiMo API client via OpenRouter."""
import httpx
import json

class MiMoClient:
    def __init__(self, config, token_tracker=None):
        self.config = config
        self.tracker = token_tracker
        self.base_url = config.base_url

    def complete(self, prompt: str, system: str = "") -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/harleyrahma-gif/mimo-code-reviewer",
        }

        try:
            with httpx.Client(timeout=120) as client:
                resp = client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()

                usage = data.get("usage", {})
                if self.tracker:
                    self.tracker.add(usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0))

                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                # Rate limited - retry once
                import time
                time.sleep(5)
                return self.complete(prompt, system)
            return "[]"
        except Exception:
            return "[]"
