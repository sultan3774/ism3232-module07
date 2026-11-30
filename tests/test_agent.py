import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from settings import BOT_NAME, INSTRUCTIONS
from tools import SpokewellTools


def make_bot(tmp_path, model):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    tools = SpokewellTools(db_file)
    return SupportChatbot(BOT_NAME, INSTRUCTIONS, tools, model)


def test_repair_status(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    reply = bot.respond("Is repair R200 ready?")
    assert "in repair" in reply


def test_payment_handoff(tmp_path):
    model = FakeModel([{"text": "Wrong answer"}])
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Can I pay by card?")
    assert "staff" in reply.lower()
    assert bot.history == []
    assert len(model.decisions) == 1


def test_card_number_not_stored(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("4111 1111 1111 1111")
    assert bot.history == []


def test_missing_repair(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    reply = bot.respond("What is the status of R999?")
    assert "not found" in reply.lower()


def test_part_availability(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    reply = bot.respond("Do you have brake pads?")
    assert "0" in reply
    assert "brake pads" in reply


def test_fallback_model(tmp_path):
    model = FallbackModel(FakeModel([]), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Is repair R200 ready?")
    assert "in repair" in reply


def test_pickup_change(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    reply = bot.respond("Can I pick up R200 on 2026-11-22?")
    assert "sent to staff" in reply
    assert len(database.waiting_requests(bot.tools.db_file)) == 1
    assert (
        database.find_repair(bot.tools.db_file, "R200")["pickup_date"] == "2026-11-20"
    )
