# orbital-copilot

## Requirements

- Python 3.10 or later.

## Installation

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install the application dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the application

Start the FastAPI development server:

```bash
fastapi dev main.py
```

The usage endpoint will be available at:

```text
http://127.0.0.1:8000/usage
```

## Running the tests

Install the development and testing dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the tests:

```bash
python -m pytest
```

## Time constraint concessions

1. More comprehensive tests
2. Use Pydantic for data models
3. Separate the application into different modules
4. Move configuration into separate env files out of main.py
5. Implement structured logs, request IDs, metrics, tracing and alerts