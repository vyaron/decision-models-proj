from typesafe_sdk import Choice, Noul, Score, TypeSafeClient

# The store's policy. It stays the same for every request.
POLICY = (
    "Phones can be returned for a full refund, or exchanged for another phone, "
    "within 10 days of purchase, "
    "as long as they are undamaged and in the original box."
)

# Used when you press Enter without typing a request.
SAMPLE_REQUEST = (
    "I bought this phone 7 days ago. It looks perfect, but the battery barely "
    "lasts until lunchtime, which is really frustrating. "
    "Can I bring it back and get my money back?"
)

QUIT_WORDS = {"q", "quit", "exit"}

# The sentiment scale, from worst to best.
SENTIMENT_LEVELS = ["Very negative", "Negative", "Neutral", "Positive", "Very positive"]

# The questions we ask about it, each with a typed answer.
questions = {
    # Noul: a yes/no question, answered as a probability between 0 and 1.
    "eligible": Noul(
        instructions="Based on the policy, is this purchase still within the return window?",
    ),
    # Choice: pick exactly one of the named options.
    "category": Choice(
        # Judge the customer's wish, not what the policy offers.
        instructions=(
            "What does the customer want to get in the end? "
            "Judge only from the customer's message, not from what the policy offers."
        ),
        criteria={
            "refund": "The customer wants their money back and does not want a replacement.",
            "exchange": "The customer wants a different item instead, such as another color, size or model.",
            "repair": "The customer wants their item fixed and wants to keep it.",
            "other": "None of the above.",
        },
    ),
    # Score: a position on an ordered scale, from 0 to len(criteria) - 1.
    "sentiment": Score(
        instructions="How does the customer feel, judging by their message?",
        criteria=SENTIMENT_LEVELS,
    ),
}


def show_result(result) -> None:
    eligible = result.nouls["eligible"].noul
    category = result.choices["category"]
    sentiment = result.scores["sentiment"].score

    max_level = len(SENTIMENT_LEVELS) - 1
    nearest = SENTIMENT_LEVELS[max(0, min(max_level, round(sentiment)))]
    verdict = "Yes" if eligible >= 0.5 else "No"

    print()
    print("  Decision")
    print(f"    Within return window : {verdict}  ({eligible:.0%} confident it is allowed)")
    print(f"    Request type         : {category.choice}")
    ranked = sorted(category.probabilities.items(), key=lambda item: item[1], reverse=True)
    print("                           " + "  ".join(f"{name} {p:.0%}" for name, p in ranked))
    print(f"    Customer sentiment   : {nearest}  (score {sentiment:.2f} on a 0-{max_level} scale)")
    print()


def read_request() -> str | None:
    """Ask for the next customer request. Returns None when the user wants to stop."""
    try:
        text = input("Customer request> ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    if text.lower() in QUIT_WORDS:
        return None
    if not text:
        print(f'  (using the sample request: "{SAMPLE_REQUEST}")')
        return SAMPLE_REQUEST
    return text


def main() -> None:
    print("Return-request assistant")
    print(f"Policy: {POLICY}")
    print("Type a customer request and press Enter.")
    print("Press Enter on an empty line to use the sample request; type 'q' to quit.")
    print()

    with TypeSafeClient(
        base_url="http://localhost:11434",  # local Ollama server
        api_key="ollama",
        model="tev1:0.8b",
        timeout=120,
    ) as client:
        while (request := read_request()) is not None:
            state = {"policy": POLICY, "request": request}
            print("  Thinking...")
            try:
                result = client.system_one(state=state, questions=questions)
            except KeyboardInterrupt:
                print("\n  Cancelled.\n")
                continue
            except Exception as error:
                print(f"  Something went wrong: {error}\n")
                continue
            show_result(result)

    print("Bye!")


if __name__ == "__main__":
    main()
