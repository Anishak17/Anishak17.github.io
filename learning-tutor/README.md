# Learning tutor

A small Python command-line tutor, built on the Claude API, for learning Python → C#/.NET → Angular → full stack → AI engineering for interviews.

It explains concepts, writes graded exercises, asks likely interview questions, and reviews your answers with hints. It does not write solutions or your project code.

**Why this matters for interviews:** senior interviewers probe whether you built your own work and understand it. Use the tutor to learn, then write the code yourself and be ready to explain every line out loud. If you can't explain it without the tutor, you don't know it yet.

## Free option (no API key): use Claude Pro

If you don't want to pay for an API, follow [PROMPT.md](PROMPT.md). It gives you the same tutor as a Claude Project instruction, which you use with your existing Claude Pro plan.

The Python script below needs an API key, which is billed separately from Claude Pro.

## Setup (Python script, needs API key)

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment:
   ```bash
   cd learning-tutor
   python -m venv .venv
   source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Get an API key from the Anthropic Console and set it for this terminal session. Do not put the key in a file you commit.
   ```bash
   export ANTHROPIC_API_KEY="your-key"              # macOS/Linux
   $env:ANTHROPIC_API_KEY = "your-key"              # Windows PowerShell
   ```
4. Optional: pick a different model with `export TUTOR_MODEL=claude-haiku-5-5` (cheaper) or another model ID.

## Usage

```bash
python tutor.py topics                          # list topics
python tutor.py explain csharp                  # beginner explanation + questions to answer
python tutor.py explain angular --focus "services vs components"
python tutor.py exercise dotnet --level 2       # saved to work/
python tutor.py quiz system-design              # 5 interview questions, saved to work/
python tutor.py review work/dotnet-exercise-l2.md --context work/dotnet-exercise-l2.md
```

Suggested loop for each topic:
1. `explain` the topic, then answer its questions in your own words.
2. `exercise` at level 1, write the code yourself in your own file.
3. `review` your file. Fix it using the hints, not by copying an answer.
4. `quiz` the topic. Answer the questions in the file it saves, then `review` that file.
5. Close the terminal and explain your answer out loud, without notes.

Your answers and generated tasks go in `learning-tutor/work/`, which is git-ignored.

## Learning path

Pace guide: about 1 to 2 hours a day gets through each phase in 1 to 3 weeks. Spend more time on the "build and explain" steps than on reading.

**Phase 1: Python for interviews (you know the basics)**
- Classes, `__init__`, properties, dunder methods, dataclasses
- Type hints, `typing`, `pydantic` basics
- Generators, decorators, context managers, `asyncio`
- `pytest`, virtualenvs, packaging
- Build: a small script that calls an API, handles errors, and has tests.

**Phase 2: C# (syntax and ideas you already know from Python)**
- Static types, `var`, nullable reference types, records
- Classes, interfaces, abstract classes, generics
- `async`/`await`, `Task`, LINQ (like list comprehensions and `map`/`filter`)
- Build: rewrite your Python script in C# console app form.

**Phase 3: .NET**
- Project structure (`.csproj`, `Program.cs`, `appsettings.json`)
- Dependency injection in ASP.NET Core
- Building a Web API with controllers or minimal APIs
- Entity Framework Core basics (DbContext, migrations)
- Build: a small REST API with two endpoints and one database table.

**Phase 4: Angular**
- Components, templates, data binding, directives
- Services and dependency injection
- `HttpClient`, Observables, RxJS operators (`map`, `switchMap`)
- Routing and forms
- Build: a page that lists items from your API and creates a new one.

**Phase 5: Full-stack basics**
- HTTP methods, status codes, JSON, CORS
- Authentication (tokens, what they are and where to store them)
- SQL basics: joins, indexes, transactions
- Docker basics, deployment, logging, errors

**Phase 6: AI engineering (the core of your interviews)**
- LLM APIs: messages, system prompts, tool use, streaming, token costs (`python tutor.py explain llm-apis`)
- RAG: embeddings, chunking, retrieval, evaluation (`python tutor.py explain rag`)
- System design for AI services: latency, caching, queues, monitoring, cost (`python tutor.py explain system-design`)
- Build: a small RAG service with an evaluation set, and be ready to explain every design choice.

## How the tutor is built

- `tutor.py` has one function, `ask()`, that sends a system prompt and a task to the Claude Messages API. Each command just builds a different prompt.
- `BASE_RULES` holds the teaching rules: no solutions, hints only, ask the learner to explain back. Change this to change the tutor's behavior.
- `TOPICS` holds the topic list. Add a line to add a topic.

Good next steps for you to build yourself: save progress to a JSON file, add a `grade` command that scores against a rubric, or add a mock interview loop that asks one question at a time.
