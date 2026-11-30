# fake_model.py
# Author: Sultan Ali


class FakeModel:
    def __init__(self, decisions):
        self.decisions = list(decisions)

    def decide(self, instructions, history, tools):
        if not self.decisions:
            return None
        return self.decisions.pop(0)
