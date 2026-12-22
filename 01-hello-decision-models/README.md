# 01 – Hello, decision models

A first look at decision models with `typesafe-sdk`. The script is a small interactive
return-request assistant: you type a customer's message, and a local model checks it against
the store's return policy. It answers three questions, each with a typed answer:

| Question    | Type     | Answer                                                         |
|-------------|----------|----------------------------------------------------------------|
| `eligible`  | `Noul`   | The probability (0–1) that the purchase is within the return window |
| `category`  | `Choice` | One of `refund`, `exchange`, `repair`, `other`, with the probability of each |
| `sentiment` | `Score`  | A position on a 5-level scale, from 0 (Very negative) to 4 (Very positive) |

The policy: phones can be returned for a refund, or exchanged, within **10 days** if they're undamaged and in the original box.
There's a built-in sample request (a phone bought **7 days ago** with a disappointing battery), or
you can type your own.

## Requirements

- **[uv](https://docs.astral.sh/uv/)**, a recent version. The project needs Python 3.15.0, and
  older versions of `uv` don't know about it (see [Troubleshooting](#troubleshooting)).
  `uv` downloads Python 3.15 for you, so you don't need to install it yourself.
- **[Ollama](https://ollama.com/)**, running locally on `http://localhost:11434`.
- The **`tev1:0.8b`** model, downloaded into Ollama.

## Setup

```
uv self update
ollama pull tev1:0.8b
```

Make sure Ollama is running: open the Ollama app, or run `ollama serve`. You can check it with
`ollama list`.

## Run

From this folder:

```
uv run main.py
```

The first run creates a `.venv`, downloads Python 3.15 if needed and installs the dependencies
from `uv.lock`.

The script then asks for requests, one at a time:

- Type a customer request and press **Enter** to see the decision.
- Press **Enter** on an empty line to use the sample request.
- Type `q`, `quit` or `exit` (or press **Ctrl+C**) to stop.

A session looks like this (the numbers depend on the model):

```
Return-request assistant
Policy: Phones can be returned for a full refund, or exchanged for another phone, within 10 days ...
Type a customer request and press Enter.
Press Enter on an empty line to use the sample request; type 'q' to quit.

Customer request> I got this phone 3 weeks ago and the screen is cracked, can you fix it?
  Thinking...

  Decision
    Within return window : No  (4% confident it is allowed)
    Request type         : repair
                           repair 72%  refund 18%  exchange 6%  other 4%
    Customer sentiment   : Negative  (score 1.10 on a 0-4 scale)

Customer request> q
Bye!
```

Requests worth trying, to see the answers change:

- `Bought it 2 days ago, love it, but I'd like the blue one instead.` (exchange, positive)
- `This phone is 3 weeks old and keeps restarting. Fix it!` (outside the window, repair)
- `Do you sell phone cases?` (other)

## Make it your own

Everything lives in [main.py](main.py):

- `POLICY` and `SAMPLE_REQUEST`: the facts the model reasons about. Change the wording,
  the number of days, the product.
- `questions`: what you ask. Add or remove options in `Choice`, change the levels in
  `SENTIMENT_LEVELS`, or add new questions.
- `show_result`: how the answers are printed.

## Tips for wording the questions

Small models take the wording of `instructions` and `criteria` literally. When this demo still said
"returned for a full refund" in the policy, the request `bought 5 days ago, wanted the pink one
instead` came back as `refund` (93%), because the model followed the policy's wording rather than
the customer's wish. Two changes fixed it (now `exchange`, 90%):

- The policy mentions every outcome you want the model to tell apart (refund *and* exchange).
- The instructions say to judge the customer's message, not the policy, and the criteria give
  concrete examples ("another color, size or model").

The probabilities printed under "Request type" show how sure the model is. When the top two are
close, rephrase the criteria and try again.

## Troubleshooting

**`error: No interpreter found for Python 3.15.0 in managed installations, search path, or registry`**
Your `uv` is too old to know about Python 3.15.0 (`uv python list` shows only `3.15.0a2` or
nothing at all). Update it with `uv self update`. If that fails, reinstall it:

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Connection refused or timeout**
Ollama isn't running, or the model isn't downloaded. Run `ollama list` and check that
`tev1:0.8b` is listed.
