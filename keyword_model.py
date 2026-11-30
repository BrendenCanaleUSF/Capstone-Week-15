class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "repair" in text or "ticket" in text or "bike" in text:
            return {
                "tool": "look_up_repair",
                "arguments": {"ticket_id": last["content"]},
            }
        if "stock" in text or "part" in text or "price" in text:
            return {"tool": "check_part", "arguments": {"name": last["content"]}}
        if "hello" in text or "hi" in text:
            return {"text": "Hello! How can I help you with your bike or parts today?"}
        return {
            "text": "I'm not sure how to help with that. I can check a repair ticket or part stock."
        }
