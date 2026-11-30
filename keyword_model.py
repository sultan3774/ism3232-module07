import re


class KeywordModel:
    def decide(self, instructions, history, tools):
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()
        ticket = re.search(r"\bR\d+\b", text, re.IGNORECASE)
        date = re.search(r"\d{4}-\d{2}-\d{2}", text)

        if "pickup" in text or "pick up" in text or "change" in text:
            if ticket and date:
                return {
                    "tool": "request_pickup_change",
                    "arguments": {
                        "ticket_id": ticket.group().upper(),
                        "new_value": date.group(),
                    },
                }

            return {"text": "Please provide the repair ID and new pickup date."}

        if "repair" in text or "status" in text or "ready" in text:
            return {
                "tool": "look_up_repair",
                "arguments": {"ticket_id": last["content"]},
            }

        if any(
            word in text
            for word in [
                "stock",
                "part",
                "brake pads",
                "inner tube",
                "bike chain",
                "pedals",
                "tire",
            ]
        ):
            return {
                "tool": "check_part",
                "arguments": {"item": last["content"]},
            }

        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}

        return {"text": "I can help with repairs, parts, and pickup dates."}
