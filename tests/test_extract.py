"""Reading papers into the form, with a pretend model so there's no API key and no cost."""

import copy
import json
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Any

import httpx
import pytest
from llmkit import LLMClient, Settings

from app.core.papers import Papers
from app.extract import read_papers
from app.ingest import load

KEY = json.loads(Path("data/shipments/01.json").read_text())["papers"]
Model = tuple[LLMClient, list[httpx.Response], list[Any]]


def reply(arguments: str) -> httpx.Response:
    call = {
        "id": "call_1",
        "type": "function",
        "function": {"name": "record_papers", "arguments": arguments},
    }
    choice = {"message": {"content": None, "tool_calls": [call]}, "finish_reason": "tool_calls"}
    usage = {"prompt_tokens": 100, "completion_tokens": 10}
    return httpx.Response(200, json={"model": "m", "choices": [choice], "usage": usage})


@pytest.fixture
async def model() -> AsyncGenerator[Model]:
    """A pretend model: the client, its next replies, and the requests it received."""
    replies: list[httpx.Response] = []
    requests: list[Any] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        return replies.pop(0)

    settings = Settings(provider_api_key="k", base_url="http://model", max_retries=0)
    async with LLMClient(settings, transport=httpx.MockTransport(answer)) as client:
        yield client, replies, requests


async def test_the_model_has_to_fill_in_the_form(model: Model) -> None:
    client, replies, requests = model
    replies.append(reply(json.dumps(KEY)))
    papers, used = await read_papers(client, load(Path("data/shipments/01.pdf")), "m")
    assert papers == Papers.model_validate(KEY)
    assert used.input_tokens == 100
    assert requests[0]["tool_choice"]["function"]["name"] == "record_papers"
    assert requests[0]["reasoning_effort"] == "none"
    assert "LH-2207" in requests[0]["messages"][0]["content"]


async def test_a_bad_form_gets_one_more_try(model: Model) -> None:
    client, replies, requests = model
    replies += [reply('{"goods": []}'), reply(json.dumps(KEY))]
    papers, used = await read_papers(client, load(Path("data/shipments/01.pdf")), "m")
    assert papers.invoice_number == "LH-2207"
    assert used.input_tokens == 200
    assert "Your last answer was rejected" in requests[1]["messages"][0]["content"]


async def test_a_made_up_factory_is_blanked_out(model: Model) -> None:
    client, replies, _ = model
    invented = copy.deepcopy(KEY)
    invented["goods"][0]["maker"] = {"name": "Saigon Nut Factory", "address": "1 Nut Road"}
    invented["goods"][0]["registration"] = "19876543210"
    replies.append(reply(json.dumps(invented)))
    papers, _ = await read_papers(client, load(Path("data/shipments/01.pdf")), "m")
    assert papers.goods[0].maker.name is None
    assert papers.goods[0].registration is None
    assert papers.seller.name == "Lotus Harbor Trading Co., Ltd."


async def test_two_bad_forms_are_an_error(model: Model) -> None:
    client, replies, _ = model
    replies += [reply("{}"), reply("{}")]
    with pytest.raises(ValueError, match="couldn't fill in the form"):
        await read_papers(client, load(Path("data/shipments/01.pdf")), "m")


async def test_a_scan_is_sent_as_pictures(model: Model) -> None:
    client, replies, requests = model
    replies.append(reply(json.dumps(KEY)))
    await read_papers(client, load(Path("data/shipments/04.pdf")), "m")
    kinds = [part["type"] for part in requests[0]["messages"][0]["content"]]
    assert kinds == ["text", "image_url", "image_url"]


async def test_a_name_on_a_scanned_page_is_kept(model: Model) -> None:
    client, replies, requests = model
    only_on_the_scan = {"name": "Second Page Shipping", "address": "2 Scan Road, Izmir, Turkey"}
    replies.append(reply(json.dumps(KEY | {"shipper": only_on_the_scan})))
    papers, _ = await read_papers(client, load(Path("data/shipments/09.pdf")), "m")
    assert papers.shipper.name == "Second Page Shipping"
    kinds = [part["type"] for part in requests[0]["messages"][0]["content"]]
    assert kinds == ["text", "image_url"]
