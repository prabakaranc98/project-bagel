"""Our agent as a Harbor agent. Skipped unless Harbor is installed: uv run --with harbor pytest."""

import pytest

pytest.importorskip("harbor")

from brainharness.harness.harbor_agent import BrainInquire, ReplayAnswers, statement_from  # noqa: E402

# The words of Harbor's DABstep adapter around one question.
INSTRUCTION = """You are an expert data analyst and you will answer factoid questions by referencing files in the data directory: `/app/data/`
Don't forget to reference any documentation in the data dir before answering a question.

Here is the question you need to answer: How many orders are there?

Here are the guidelines you MUST follow when answering the question above: Answer must be just a number.

Before answering the question, reference any documentation in the data dir and leverage its information in your reasoning / planning.

When you have computed the final answer, write ONLY the final answer to `/app/answer.txt` (e.g. if the answer is 42, the file should contain just `42`).
"""


def test_both_runners_ask_the_question_in_the_same_words():
    # our own runner builds the same statement from the benchmark's question and guidelines
    assert statement_from(INSTRUCTION) == "How many orders are there?\n\nHow to write the answer: Answer must be just a number."
    assert statement_from("Something else entirely.") == "Something else entirely."


def test_the_agents_can_be_named_to_harbor(tmp_path):
    assert BrainInquire.import_path() == "brainharness.harness.harbor_agent:BrainInquire"
    agent = BrainInquire(logs_dir=tmp_path, model_name="gpt-6-luna", layer="read", max_usd="0.05")
    assert agent.layer == "read" and agent.limits.usd == 0.05
    answers = tmp_path / "answers.json"
    answers.write_text('{"dabstep-5": "NL"}')
    assert ReplayAnswers(logs_dir=tmp_path, answers=str(answers)).answers == {"dabstep-5": "NL"}


def test_a_large_file_goes_into_the_container_by_upload(tmp_path):
    """A command line has a length limit; a large discovered layer went over it on ADE-bench."""
    import asyncio
    from pathlib import Path

    from brainharness.harness import harbor_agent

    class Result:
        return_code, stdout, stderr = 0, "", ""

    class Environment:
        def __init__(self):
            self.commands, self.uploads = [], []

        async def exec(self, command, timeout_sec=None, cwd=None):
            self.commands.append(command)
            return Result()

        async def upload_file(self, source, target):
            self.uploads.append((Path(source).read_text(), target))

    env = Environment()
    asyncio.run(harbor_agent._put(env, "/app/layer/semantic_model.yaml", "x" * 200_000))
    assert env.uploads and env.uploads[0][1] == "/app/layer/semantic_model.yaml" and len(env.uploads[0][0]) == 200_000
    assert all(len(c) < 1_000 for c in env.commands)
