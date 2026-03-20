import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import pytest, pytest_asyncio
from httpx import ASGITransport, AsyncClient
from main import app
from db import tool_registry, tool_name_unique_index, trace_store


# async test client
@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


# reset DB before each test
@pytest_asyncio.fixture(autouse=True)
def clear_db():
    tool_registry.clear()
    tool_name_unique_index.clear()
    trace_store.clear()


payload = {
    "name": "tool1",
    "description": "desc"
}


'''
Test cases
'''

# create tool and get tool_id
@pytest.mark.asyncio
async def test_create_and_get_tool(client):
    # create tool with payload
    response = await client.post("/tools/", json=payload)
    assert response.status_code == 200

    # get tool_id
    tool_id = response.json()["id"]

    response = await client.get(f"/tools/{tool_id}")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_duplicate_tool_name(client):
    # create tool with payload
    await client.post("/tools/", json=payload)

    # try recreate tool with same payload
    response = await client.post("/tools/", json=payload)

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_trace_success(client):
    # create tool
    response = await client.post("/tools/", json=payload)
    tool_id = response.json()["id"]

    # execute tool
    response = await client.post(f"/tools/{tool_id}", json={"param": "value"})
    assert response.status_code == 200

    # get traces
    response = await client.get("/traces/")
    assert response.status_code == 200

    # get traces
    trace_data = response.json()

    # check traces have status as success
    assert any(trace["status"] == "success" for trace in trace_data)
