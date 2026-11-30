# ollama_model.py
# Author: Sultan Ali

MAX_MESSAGES = 20


class OllamaModel:
    def __init__(self, model_name):
        self.model_name = model_name

    def tool_messages(self, message):
        return [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "function": {
                            "name": message["name"],
                            "arguments": message["arguments"],
                        }
                    }
                ],
            },
            {
                "role": "tool",
                "tool_name": message["name"],
                "content": message["content"],
            },
        ]

    def decide(self, instructions, history, tools):
        messages = [{"role": "system", "content": instructions}]

        for message in history[-MAX_MESSAGES:]:
            if message["role"] == "tool":
                messages += self.tool_messages(message)
            else:
                messages.append(message)

        try:
            from ollama import ResponseError, chat
        except ImportError:
            return None

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
        except (ConnectionError, ResponseError):
            return None

        if response.message.tool_calls:
            call = response.message.tool_calls[0]
            return {
                "tool": call.function.name,
                "arguments": call.function.arguments,
            }

        return {"text": response.message.content}
