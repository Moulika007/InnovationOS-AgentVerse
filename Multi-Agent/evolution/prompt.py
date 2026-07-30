"""Prompt loading and LangChain prompt rendering for Evolution."""

from pathlib import Path


PROMPT_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """Load a required prompt text file."""

    return (PROMPT_DIR / name).read_text(encoding="utf-8").strip()


def render_evolution_prompt(context_json: str) -> str:
    """Render deterministic evolution context through LangChain PromptTemplate."""

    try:
        from langchain_core.prompts import PromptTemplate
    except ImportError as exc:
        raise RuntimeError("Evolution requires langchain-core for PromptTemplate usage.") from exc

    template = PromptTemplate(
        template=(
            "{system_prompt}\n\n{developer_prompt}\n\n{output_schema}\n\n"
            "Previous-agent context JSON:\n{context_json}"
        ),
        input_variables=["system_prompt", "developer_prompt", "output_schema", "context_json"],
    )
    return template.format(
        system_prompt=load_prompt("system_prompt.txt"),
        developer_prompt=load_prompt("developer_prompt.txt"),
        output_schema=load_prompt("output_schema.txt"),
        context_json=context_json,
    )
