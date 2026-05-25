"""Token usage and cost tracking."""

# OpenRouter pricing for MiMo (per 1M tokens)
MIMO_PRICING = {"input": 0.10, "output": 0.30}

class TokenTracker:
    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self.call_count = 0

    def add(self, input_tokens: int, output_tokens: int):
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.call_count += 1

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def total_cost(self) -> float:
        input_cost = (self.input_tokens / 1_000_000) * MIMO_PRICING["input"]
        output_cost = (self.output_tokens / 1_000_000) * MIMO_PRICING["output"]
        return input_cost + output_cost

    def get_stats(self) -> dict:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "api_calls": self.call_count,
        }
