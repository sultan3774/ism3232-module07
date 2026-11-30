# fallback_model.py
# Author: Sultan Ali


class FallbackModel:
    """Ask the first model. If it has no answer, ask the second one."""

    def __init__(self, first, second):
        self.first = first
        self.second = second

    def decide(self, instructions, history, tools):
        decision = self.first.decide(instructions, history, tools)
        if decision is None:
            return self.second.decide(instructions, history, tools)
        return decision
