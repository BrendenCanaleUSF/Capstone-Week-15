import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import SpokewellTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Sam", "Be friendly.", SpokewellTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_repair", {"ticket_id": "R201"}),
            {"text": "Your kids bike R201 is ready for pickup."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Is my repair R201 ready?")
    assert "Repair R201 (kids bike) is ready" in bot.history[1]["content"]


def test_made_up_pickup_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {"ticket_id": "R200", "new_date": "2026-12-01"},
            ),
            {"text": "What date would you like to pick it up?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup date on repair R200")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_handoff_word_skips_model_and_hands_off(tmp_path):
    model = FakeModel([{"text": "Sure, give me your card number."}])
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Can I pay with my card right now?")
    assert (
        "human" in reply.lower() or "staff" in reply.lower() or "hand" in reply.lower()
    )
    assert len(bot.history) == 2


def test_fallback_uses_keyword_model_when_primary_is_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Is repair R200 done?")
    assert "R200" in reply
    assert "in repair" in reply
