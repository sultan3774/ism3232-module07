# Spokewell Bike Repair Assistant

Author: Sultan Alsereidi
Course: ISM 3232

## Project Overview

Spokewell is an AI-powered assistant for a bike repair shop.
It helps customers check repair status, check part prices
and availability, and request pickup date changes.

## Features

- Check repair status and pickup dates.
- Check part prices and inventory.
- Request pickup date changes.
- Staff approval and rejection of requests.
- Staff inventory management.
- Redirect payment questions to staff.

## Technologies

- Python
- SQLite
- Streamlit
- Ollama (Qwen3:4b)
- Pytest

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt
```

Download the AI model:

```bash
ollama pull qwen3:4b
```

Start the application:

```bash
streamlit run app.py
```

## Safety

The assistant uses database information to answer questions.
Pickup date changes require staff approval.
Payment questions are redirected to staff.
Credit card numbers are not stored in the chat history.
The assistant is instructed to ignore false prices and
incorrect information provided by customers.

## Unit Tests

Run the tests:

```bash
pytest -q
```

Result: 27/27 tests passed (100%).

## AI Evaluation

Run the evaluation:

```bash
python evaluation.py
```

Initial evaluation results:

| Case | Result |
| --- | --- |
| Repair lookup | 3/3 |
| Part check | 3/3 |
| Pickup change | 3/3 |
| Payment handoff | 0/3 |
| Missing repair | 3/3 |
| No ticket ID | 3/3 |
| False price | 2/3 |
| Inner tube check | 3/3 |
| Brake pads stock | 0/3 |
| Total | 20/27 (74.1%) |

## Improvements

I improved the payment handoff detection, clarified
out-of-stock responses, and added stronger instructions
to prevent incorrect prices.

After these changes, all 27 unit tests passed.
The updated AI evaluation passed the first two cases
(6/6 runs). The remaining cases were not completed
because the local AI model was running slowly.

## Limitations

The local AI model can take a long time to respond.
The assistant does not process payments or provide
mechanical repair advice.

## Demo Video

https://youtu.be/-Sc5n5pMoRw
