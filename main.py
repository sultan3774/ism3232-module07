from agent import SupportChatbot
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import BOT_NAME, DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools


def main():
    tools = SpokewellTools(DB_FILE)
    model = FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())
    bot = SupportChatbot(BOT_NAME, INSTRUCTIONS, tools, model)

    print(f"Welcome to {BOT_NAME}")

    while True:
        message = input("You: ")
        if message.lower() in ("quit", "exit"):
            break
        print(bot.respond(message))


if __name__ == "__main__":
    main()
