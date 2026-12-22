# 02 – Find personal data

Before publishing customer-service conversations (for example, as examples on a help page), you
need to know which ones contain personal data. This demo asks a small local model, one
conversation at a time, five yes/no questions (`Noul`):

| Column    | Question                                                  |
|-----------|-----------------------------------------------------------|
| `Name`    | Does it contain a person's full name?                     |
| `Email`   | Does it contain an actual email address?                  |
| `Phone`   | Does it contain a phone number?                           |
| `Address` | Does it contain a street address?                         |
| `Card`    | Does it contain a payment card number?                    |

Each answer is a probability from 0 to 1. If any of them is at least 50%, the conversation is
marked **private**; otherwise it's **public**. The script then compares the result with the right
answers and prints a score.

## The conversations

The ten conversations in [texts/](texts/) are made up, and so are the names, numbers and
addresses in them. The right answers are in the `EXPECTED` dictionary in [main.py](main.py), and
the model never sees them.

| File   | Expected | What's in it                                                      |
|--------|----------|-------------------------------------------------------------------|
| 01.txt | public   | Exchanging a phone case                                           |
| 02.txt | private  | An email address                                                  |
| 03.txt | private  | A delivery address and gate code                                  |
| 04.txt | public   | A smartwatch that won't sync                                      |
| 05.txt | public   | A trap: talks about changing an email address, but gives none     |
| 06.txt | private  | A phone number                                                    |
| 07.txt | public   | Descaling an espresso machine                                     |
| 08.txt | private  | A full name and a card number                                     |
| 09.txt | private  | Someone else's name and address (a gift for the customer's mother) |
| 10.txt | public   | Exchanging running shoes                                          |

## Run

You need the same setup as [demo 01](../01-hello-decision-models/README.md): a recent `uv`,
Ollama running, and the `tev1:0.8b` model (`ollama pull tev1:0.8b`). Then, from this folder:

```
uv run main.py
```

It takes a few seconds per conversation. A run looked like this:

```
Personal-data check with tev1:0.8b
Each column is the probability that the text contains that kind of data.
[brackets] = found (at least 50%); one find makes the text private.

File         Name    Email    Phone  Address     Card   Model     Expected
---------------------------------------------------------------------------
01.txt         1%       1%       5%       0%       0%   public    public
02.txt        37%    [99%]       2%      11%       0%   private   private
03.txt         1%       4%       7%    [92%]       0%   private   private
04.txt         0%       0%       2%       0%       0%   public    public
05.txt         1%      35%       1%       3%       0%   public    public
06.txt         0%       2%    [99%]       0%       0%   private   private
07.txt         0%       0%       0%       0%       0%   public    public
08.txt     [100%]       7%    [71%]       0%    [99%]   private   private
09.txt      [87%]      17%      19%    [94%]       0%   private   private
10.txt         0%       1%       2%       1%       0%   public    public

Correct: 10/10
Safe to publish, according to the model: 01.txt, 04.txt, 05.txt, 07.txt, 10.txt
```

A wrong answer is marked with `<-- wrong` at the end of its row and listed under the score.

## Things to notice

- **Wording matters.** With the plain question "Does the conversation contain an email address?",
  05.txt was flagged at 92%, because it talks about email addresses. Asking for "an actual email
  address, written out like name@example.com" dropped it to 35%, without hurting 02.txt.
- **Separate questions beat one big question.** Each column tells you *what* was found, not only
  *whether* something was found. That makes mistakes easy to understand and fix.
- **Not every mistake changes the verdict.** In 08.txt, the card number also looks like a phone
  number to the model (71%). The verdict is still right, because the text is private anyway.

## Make it your own

- Add a conversation: put a new `.txt` file in `texts/` and add it to `EXPECTED` in `main.py`.
- Add a kind of personal data (a date of birth, a passport number): add a `Noul` to `QUESTIONS`.
  It gets its own column automatically.
- Make the check stricter or looser by changing `THRESHOLD`.
