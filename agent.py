# agent.py
# Author: Sultan Ali

import re

HANDOFF_WORDS = ["payment", "pay", "card", "credit", "refund"]


class SupportChatbot:
    def __init__(self, name, instructions, tools, model):
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def needs_human(self, text):
        for word in HANDOFF_WORDS:
            if word in text.lower():
                return True

        return bool(re.search(r"(?:\d[ -]?){13,19}", text))

    def respond(self, user_message):
        if self.needs_human(user_message):
            return "Please speak with a staff member for help with payments."

        self.history.append({"role": "user", "content": user_message})

        for _ in range(3):
            decision = self.model.decide(
                self.instructions,
                self.history,
                self.tools.tool_list(),
            )

            if decision is None:
                break

            if "text" in decision:
                reply = decision["text"]
                self.history.append({"role": "assistant", "content": reply})
                return reply

            if "tool" in decision:
                name = decision["tool"]
                arguments = decision.get("arguments", {})

                result = self.tools.run(name, arguments, self.history)

                self.history.append(
                    {
                        "role": "tool",
                        "name": name,
                        "arguments": arguments,
                        "content": result,
                    }
                )
            else:
                break

        reply = "Please speak with a staff member for more help."
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def count_user_messages(self):
        return sum(1 for message in self.history if message["role"] == "user")
