import uuid
from typing import List

from db import tool_registry
from fastapi import FastAPI

from executor import create_update_trace_record, execute_tool
from models import (
    ExecutionTrace,
    ToolRegistryCreate,
    ToolRegistryResponse,
    TraceStatus
)
from registry import create_registry, delete_registry_by_id, get_all_registries, get_registry_by_id
from executor import get_trace_by_id, get_all_traces

# app initialized
app = FastAPI()


'''
Registry Tools API Endpoints
'''
@app.post("/tools/", response_model=ToolRegistryResponse)
async def create_tool_registry(registry_data: ToolRegistryCreate) -> ToolRegistryResponse:
    return await create_registry(registry_data)


@app.get("/tools/{tool_id}", response_model=ToolRegistryResponse)
async def get_tool_registry_by_id(tool_id: uuid.UUID) -> ToolRegistryResponse:
    return await get_registry_by_id(tool_id)


@app.get("/tools/", response_model=list[ToolRegistryResponse])
async def get_all_tool_registries() -> List[ToolRegistryResponse]:
    return await get_all_registries()


@app.delete("/tools/{tool_id}", response_model=ToolRegistryResponse)
async def delete_tool_registry_by_id(tool_id: uuid.UUID) -> ToolRegistryResponse:
    return await delete_registry_by_id(tool_id)


'''
Execution Trace API Endpoints
'''
@app.post("/tools/{tool_id}")
async def execute_tool_endpoint(tool_id: uuid.UUID, input_params: dict) -> dict:
    # create a pending trace record before execution
    trace_id = uuid.uuid4()
    await create_update_trace_record(
        trace_id=trace_id,
        tool_id=tool_id,
        tool_name=tool_registry[tool_id].name if tool_id in tool_registry else "unknown_tool",
        input_params=input_params,
        status=TraceStatus.PENDING
    )
    return await execute_tool(trace_id, tool_id, input_params)


@app.get("/traces/{tool_id}", response_model=ExecutionTrace)
async def get_trace_by_id(tool_id: uuid.UUID) -> ExecutionTrace:
    return await get_trace_by_id(tool_id)


@app.get("/traces/", response_model=list[ExecutionTrace])
async def get_all_trace_docs() -> List[ExecutionTrace]:
    return await get_all_traces()
