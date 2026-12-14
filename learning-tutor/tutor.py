#!/usr/bin/env python3
"""Learning tutor for Python -> C#/.NET -> Angular -> full stack -> AI.

It explains, writes graded exercises, asks interview questions and reviews
your answers with hints. It never writes solutions or your project code.
Run `python tutor.py --help` for commands.
"""
import argparse
import os
import sys
from pathlib import Path

import anthropic

MODEL = os.environ.get("TUTOR_MODEL", "claude-sonnet-5-5")
WORK_DIR = Path(__file__).resolve().parent / "work"
MAX_ANSWER_CHARS = 20_000

TOPICS = {
    "python": "Python beyond basics: classes, decorators, generators, type hints, virtualenvs, pytest",
    "csharp": "C# for Python developers: static types, classes, interfaces, async/await, LINQ, nullable types",
    "dotnet": ".NET basics: project structure, dependency injection, ASP.NET Core Web API, Entity Framework Core",
    "angular": "Angular basics: components, templates, services, dependency injection, RxJS observables, routing, HttpClient",
    "fullstack": "How frontend, REST APIs, backend and databases fit together: JSON, status codes, auth basics, SQL basics",
    "llm-apis": "Calling LLM APIs: messages, system prompts, tool use, streaming, token costs, structured output",
    "rag": "Retrieval-augmented generation: embeddings, chunking, vector search, evaluation",
    "system-design": "Designing an AI service: latency, caching, queues, observability, cost, failure handling",
}

BASE_RULES = """You are a patient tutor for someone preparing for senior AI engineering interviews.
They know basic Python and are new to C#, .NET, Angular and full-stack work.

Rules:
- Explain at a beginner level. Compare to Python when that helps.
- Never write a complete solution to an exercise or a quiz question.
- Never write code for the learner's own project. Snippets may only show a different, tiny example (under 5 lines).
- Push the learner to explain things back in their own words. Ask "why" and "what would happen if", not only "what".
- When reviewing, give hints as questions or as names of concepts to look up. Do not give the fix.
- Interviewers check whether the candidate built and understands their own work. Keep that in mind."""


def get_client():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set. See the README, section 'Setup'.")
    return anthropic.Anthropic()


def ask(system, prompt, max_tokens=1500):
    resp = get_client().messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in resp.content if block.type == "text")


def check_topic(topic):
    if topic not in TOPICS:
        sys.exit(f"Unknown topic '{topic}'. Run: python tutor.py topics")


def save(name, text):
    WORK_DIR.mkdir(exist_ok=True)
    path = WORK_DIR / name
    path.write_text(text, encoding="utf-8")
    return path


def cmd_topics(_args):
    for key, desc in TOPICS.items():
        print(f"{key:14} {desc}")


def cmd_explain(args):
    check_topic(args.topic)
    focus = args.focus or "the core ideas a beginner needs first"
    prompt = (
        f"Topic: {TOPICS[args.topic]}\n"
        f"Focus: {focus}\n\n"
        "Explain it in under 400 words, with one short example in a different domain. "
        "Then ask me 2 questions that make me explain the idea back in my own words."
    )
    print(ask(BASE_RULES, prompt))


def cmd_exercise(args):
    check_topic(args.topic)
    prompt = (
        f"Topic: {TOPICS[args.topic]}\n"
        f"Difficulty: {args.level} of 3 (1 = small, 3 = interview-style).\n\n"
        "Write ONE graded exercise under 300 words: the goal, the requirements, "
        "the file name to submit, and a rubric with points. "
        "Do not include a solution or any skeleton code that does the work."
    )
    text = ask(BASE_RULES, prompt)
    path = save(f"{args.topic}-exercise-l{args.level}.md", text)
    print(text)
    print(f"\nSaved to {path}\nWrite your answer in a file, then run: "
          f"python tutor.py review <your-answer-file> --context {path}")


def cmd_quiz(args):
    check_topic(args.topic)
    prompt = (
        f"Topic: {TOPICS[args.topic]}\n"
        "Write 5 questions a senior AI interviewer would likely ask about this topic. "
        "Mix concept, 'why' and 'what would you do' questions. Number them. "
        "Do not answer them. Under 250 words."
    )
    text = ask(BASE_RULES, prompt, max_tokens=800)
    path = save(f"{args.topic}-quiz.md", text + "\n\n---\nYour answers:\n")
    print(text)
    print(f"\nSaved to {path}. Answer in that file, then run: "
          f"python tutor.py review {path}")


def cmd_review(args):
    answer = Path(args.answer).read_text(encoding="utf-8")[:MAX_ANSWER_CHARS]
    task = Path(args.context).read_text(encoding="utf-8") if args.context else "(no task file given)"
    prompt = (
        "The task the learner was given:\n<task>\n" + task + "\n</task>\n\n"
        "The learner's answer:\n<answer>\n" + answer + "\n</answer>\n\n"
        "Review the answer. Output, in under 250 words:\n"
        "1. Verdict: correct, partly correct, or not yet, in one line.\n"
        "2. What is right, specifically.\n"
        "3. Up to 3 hints. Each hint is a question or a concept to look up, never the fix.\n"
        "4. One question that asks the learner to explain one choice in their answer.\n"
        "Do not rewrite their answer."
    )
    print(ask(BASE_RULES, prompt))


def build_parser():
    parser = argparse.ArgumentParser(description="Learning tutor for AI interview prep.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("topics", help="List topics").set_defaults(func=cmd_topics)

    p = sub.add_parser("explain", help="Explain a topic at beginner level")
    p.add_argument("topic")
    p.add_argument("--focus", help="A specific question or sub-topic")
    p.set_defaults(func=cmd_explain)

    p = sub.add_parser("exercise", help="Get one graded exercise (saved to work/)")
    p.add_argument("topic")
    p.add_argument("--level", type=int, choices=[1, 2, 3], default=1)
    p.set_defaults(func=cmd_exercise)

    p = sub.add_parser("quiz", help="Get 5 likely interview questions (saved to work/)")
    p.add_argument("topic")
    p.set_defaults(func=cmd_quiz)

    p = sub.add_parser("review", help="Review your answer file with hints, not solutions")
    p.add_argument("answer", help="Path to your answer file")
    p.add_argument("--context", help="Path to the exercise or quiz file")
    p.set_defaults(func=cmd_review)
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    args.func(args)
