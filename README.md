# Day 1 – How LLMs Work and Your First API Call

## Overview

This project contains the learning material and hands-on activities for **Day 1 of the AI Agents Workshop – Level 1**.

The session introduces the basic concepts behind Large Language Models (LLMs) and guides learners through making their first LLM API call using Python, Google Colab, and the Groq API.

**Case study:** Sweet Crumbs Home Bakery  
**Session duration:** 2 hours  
**Environment:** Google Colab

## Learning Objectives

By the end of this session, learners should be able to:

- Understand why AI and LLMs are widely used.
- Explain how an LLM generates text using next-token prediction.
- Understand tokens, temperature, context windows, and hallucinations.
- Explain why conversation history must be sent again with each API request.
- Identify the role of an AI engineer.
- Make a basic LLM API call using Python.

## Topics Covered

1. Why AI is everywhere now
2. What an LLM does – next-token prediction
3. Tokens and tokenization
4. Temperature and response randomness
5. Conversation history and the lack of automatic memory
6. Context windows
7. Hallucinations
8. What an AI engineer does
9. Making your first API call

## Technologies Used

- Python
- Google Colab
- Groq API
- OpenAI Python SDK

## Getting Started

### 1. Create a Groq API key

1. Visit [Groq Console](https://console.groq.com/).
2. Sign in and create an API key.
3. Open your Google Colab notebook.
4. Open **Secrets** in the Colab sidebar.
5. Add a secret named `GROQ_API_KEY` and paste your API key.
6. Enable notebook access for that secret.

**Important:** Never share your API key or commit it to GitHub.

### 2. Install the OpenAI Python SDK

```python
!pip install -q openai
```

### 3. Connect to the Groq API

```python
from google.colab import userdata
from openai import OpenAI

client = OpenAI(
    api_key=userdata.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
```

### 4. Send your first request

```python
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "user", "content": "Explain what an LLM is in simple words."}
    ]
)

print(response.choices[0].message.content)
```

## Case Study: Sweet Crumbs Home Bakery

The practical activity uses an LLM as a customer-support assistant for a home bakery.

### Bakery facts

| Product | Price |
|---|---:|
| Plum cake | Rs 500 |
| Chocolate cake | Rs 650 |
| Cupcake | Rs 80 |

The assistant should follow these business rules:

- Orders require 24 hours' notice.
- Eggless versions are available for all cakes.
- Never promise a delivery time.
- If the answer is not available in the supplied facts, reply: **"I'll check with the owner."**
- Keep responses under 50 words.
- Use a friendly tone.
- Reply in English or Telugu to match the customer's language.

### Example system prompt

```text
You are the customer-support assistant for Sweet Crumbs Home Bakery.

Business facts:
- Orders require 24 hours' notice.
- All cakes have eggless versions.
- Plum cake: Rs 500.
- Chocolate cake: Rs 650.
- Cupcake: Rs 80.

Rules:
- Never promise a delivery time.
- If the answer is not in the facts, say:
  "I'll check with the owner."
- Keep every answer under 50 words.
- Be friendly.
- Reply in English or Telugu to match the customer's language.
```

A low temperature such as `0.2` is used for more consistent customer-support responses.

## Experiments and Activities

### 1. Temperature experiment

Compare responses using temperature values such as `0.2` and `1.2`. Observe how the output changes from more predictable to more varied.

### 2. Hallucination experiment

Remove a relevant business fact and ask the assistant about delivery to Kakinada. Observe whether it invents an answer instead of acknowledging that the information is unavailable.

### 3. Conversation memory experiment

Make two separate API calls:

- First request: `My name is Ravi.`
- Second request: `What is my name?`

Observe that the second request does not automatically know the first response unless the relevant conversation history is included.

## Key Concepts

| Concept | Simple explanation |
|---|---|
| API | A way for one application to communicate with another application. |
| LLM | A model that generates text by predicting likely next tokens. |
| Token | A small piece of text processed by a language model. |
| Temperature | A setting that influences the randomness of generated responses. |
| Context window | The amount of input and conversation context a model can process at once. |
| Hallucination | When a model generates information that is incorrect or unsupported. |
| Conversation history | Earlier messages that must be included in a request when the model needs that context. |

## Repository Contents

The workshop material includes explanations, diagrams, interactive demonstrations, quizzes, and hands-on API activities. Add the original HTML workshop file and any related notebook files to this repository.

Example structure:

```text
Day-1-LLM-Fundamentals/
├── README.md
├── Day 1 - How LLMs work and your first API call.html
└── notebooks/
    └── first_api_call.ipynb
```

## Learning Outcomes

After completing the activities, learners will have:

- A basic understanding of how LLMs generate text.
- Familiarity with important LLM concepts and limitations.
- Experience connecting to the Groq API from Python.
- A simple bakery customer-support assistant prompt.
- Practical awareness of API keys and secure handling.

## Author

**DHULI TILAK**
