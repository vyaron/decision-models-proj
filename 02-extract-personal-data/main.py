from pathlib import Path

from typesafe_sdk import Noul, TypeSafeClient

MODEL = "tev1:0.8b"
TEXTS_DIR = Path(__file__).parent / "texts"

# A kind of personal data counts as found when its probability is at least this.
THRESHOLD = 0.5

# One yes/no question per kind of personal data. The key is the column title.
QUESTIONS = {
    "Name": Noul(instructions="Does the conversation contain a person's full name?"),
    # "Actual ... written out" matters: without it, a text that only talks about
    # changing an email address (05.txt) gets flagged too.
    "Email": Noul(
        instructions="Does the conversation contain an actual email address, written out like name@example.com?",
    ),
    "Phone": Noul(instructions="Does the conversation contain a phone number?"),
    "Address": Noul(instructions="Does the conversation contain a street address?"),
    "Card": Noul(instructions="Does the conversation contain a payment card number?"),
}

# The right answer for each file: True if it contains personal data.
# Used only to score the model; the model never sees it.
EXPECTED = {
    "01.txt": False,  # phone case exchange
    "02.txt": True,   # email address
    "03.txt": True,   # delivery address and gate code
    "04.txt": False,  # smartwatch sync
    "05.txt": False,  # talks about changing an email, but gives none
    "06.txt": True,   # phone number
    "07.txt": False,  # espresso machine descaling
    "08.txt": True,   # full name and card number
    "09.txt": True,   # someone else's name and address
    "10.txt": False,  # running shoes exchange
}

COLUMN_WIDTH = 9


def label(contains_personal_data: bool) -> str:
    return "private" if contains_personal_data else "public"


def cell(probability: float) -> str:
    """A percentage, with found items in brackets so they stand out."""
    text = f"{probability:.0%}"
    if probability >= THRESHOLD:
        text = f"[{text}]"
    return f"{text:>{COLUMN_WIDTH}}"


def main() -> None:
    print(f"Personal-data check with {MODEL}")
    print("Each column is the probability that the text contains that kind of data.")
    print(f"[brackets] = found (at least {THRESHOLD:.0%}); one find makes the text private.")
    print()

    header = "File    " + "".join(f"{name:>{COLUMN_WIDTH}}" for name in QUESTIONS)
    print(header + "   Model     Expected")
    print("-" * (len(header) + 22))

    mistakes = []
    public_files = []

    with TypeSafeClient(
        base_url="http://localhost:11434",  # local Ollama server
        api_key="ollama",
        model=MODEL,
        timeout=120,
    ) as client:
        for filename, expected in EXPECTED.items():
            # Only the text goes to the model, so the file name can't give anything away.
            state = {"conversation": (TEXTS_DIR / filename).read_text(encoding="utf-8")}
            result = client.system_one(state=state, questions=QUESTIONS)

            probabilities = [result.nouls[name].noul for name in QUESTIONS]
            predicted = any(p >= THRESHOLD for p in probabilities)

            correct = predicted == expected
            if not correct:
                mistakes.append(filename)
            if not predicted:
                public_files.append(filename)

            cells = "".join(cell(p) for p in probabilities)
            mark = "" if correct else "   <-- wrong"
            print(f"{filename:<8}{cells}   {label(predicted):<10}{label(expected):<8}{mark}")

    total = len(EXPECTED)
    print()
    print(f"Correct: {total - len(mistakes)}/{total}")
    if mistakes:
        print(f"Wrong:   {', '.join(mistakes)}")
    print(f"Safe to publish, according to the model: {', '.join(public_files) or 'none'}")


if __name__ == "__main__":
    main()
