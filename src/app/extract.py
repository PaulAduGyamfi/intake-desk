"""Read a shipment's papers into the form. The model only reads. The checks are in core."""

from pathlib import Path
from typing import Any

from llmkit import CompletionRequest, LLMClient, Message, Tool, Usage
from pydantic import ValidationError

from app.core.papers import Papers
from app.core.printed import keep_only_printed
from app.ingest import Document

PROMPT = Path("prompts/read_papers_v1.md")
TOOL = Tool(
    name="record_papers",
    description="Record what the papers say.",
    parameters=Papers.model_json_schema(),
)


def build_request(doc: Document, model: str, prompt_file: Path, problem: str) -> CompletionRequest:
    papers = doc.text + ("(The scanned pages are in the pictures.)" if doc.images else "")
    text = prompt_file.read_text().replace("{papers}", papers)
    if problem:
        text += f"\n\nYour last answer was rejected. Fix this and try again:\n{problem}"
    # Naming the tool in tool_choice makes the model fill in the form instead of chatting.
    extra: dict[str, Any] = {"tool_choice": {"type": "function", "function": {"name": TOOL.name}}}
    extra["reasoning_effort"] = "none"  # gpt-6-luna only takes tools with this off
    if doc.images:
        # llmkit messages are text only, so pictures go straight into the request body.
        parts: list[dict[str, Any]] = [{"type": "text", "text": text}]
        for image in doc.images:
            url = f"data:image/png;base64,{image}"
            parts.append({"type": "image_url", "image_url": {"url": url}})
        extra["messages"] = [{"role": "user", "content": parts}]
    return CompletionRequest(
        model=model,
        messages=[Message(role="user", content=text)],
        tools=[TOOL],
        extra_body=extra,
    )


async def read_papers(
    client: LLMClient, doc: Document, model: str, prompt_file: Path = PROMPT
) -> tuple[Papers, Usage]:
    """Return the filled-in form and the tokens used. Asks once more if the form is wrong."""
    used = Usage(input_tokens=0, output_tokens=0)
    problem = ""
    for _ in range(2):
        result = await client.complete(build_request(doc, model, prompt_file, problem))
        if result.usage:
            used.input_tokens += result.usage.input_tokens
            used.output_tokens += result.usage.output_tokens
        if not result.tool_calls:
            problem = "You didn't use the record_papers tool."
            continue
        try:
            papers = Papers.model_validate_json(result.tool_calls[0].arguments)
        except ValidationError as error:
            problem = str(error)
            continue
        # Scanned pages have no words to compare with, so a person has to check those.
        if not doc.images:
            papers = keep_only_printed(papers, doc.text)
        return papers, used
    raise ValueError(f"The model couldn't fill in the form. {problem}")
