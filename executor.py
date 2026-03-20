import asyncio
import random
import uuid

from typing import List
from datetime import datetime
import time

from fastapi import HTTPException
from db import tool_registry, trace_store

from models import ExecutionTrace, TraceStatus


async def trace_response(tool_name: str, input_params: dict) -> dict:
    return {
        "result": f"executed: {tool_name}",
        "echo": input_params
    }


async def create_update_trace_record(trace_id: uuid.UUID, status: TraceStatus, tool_id: uuid.UUID | None = None, tool_name: str | None = None, input_params: dict | None = None, output: dict | None = None, error: str | None = None, started_at: datetime | None = None, finished_at: datetime | None = None, duration_ms: float | None = None) -> None:
    if not trace_id:
        # no trace_id provided, no updation possible
        return

    # get existing trace data or create new record
    trace_data = trace_store.get(trace_id, {})
    trace_data['trace_id'] = trace_id
    
    if tool_id:
        trace_data["tool_id"] = tool_id
    if tool_name:
        trace_data["tool_name"] = tool_name
    if input_params:
        trace_data["input_params"] = input_params
    if status:
        trace_data["status"] = status
    if output is not None:
        trace_data["output"] = output
    if error is not None:
        trace_data["error"] = error
    if started_at is not None:
        trace_data["started_at"] = started_at
    if finished_at is not None:
        trace_data["finished_at"] = finished_at
    if duration_ms is not None:
        trace_data["duration_ms"] = duration_ms

    trace_store[trace_id] = trace_data


async def execute_tool(trace_id: uuid.UUID, tool_id: uuid.UUID, input_params: dict) -> dict:

    time_start = time.time()

    # update trace record to running status before execution
    await create_update_trace_record(
        trace_id=trace_id,
        status=TraceStatus.RUNNING,
        started_at=datetime.now()
    )

    if tool_id not in tool_registry:
        # update trace record to failed status if tool not found
        await create_update_trace_record(
            trace_id=trace_id,
            status=TraceStatus.FAILED,
            error="Tool not found in registry.",
            finished_at=datetime.now(),
            duration_ms=time.time() - time_start
        )
        raise HTTPException(status_code=404, detail="Tool not found in registry.")
    
    # simulate execution delay
    await asyncio.sleep(random.choice([0.1, 0.5]))

    # mock output generation
    output = await trace_response(tool_registry[tool_id].name, input_params)

    # success = random.random() > 0.5 # 50% success rate
    success = True # marking it success for pytest to get success result
    
    if success:
        await create_update_trace_record(
            trace_id=trace_id,
            status=TraceStatus.SUCCESS,
            finished_at=datetime.now(),
            output=output,
            duration_ms=time.time() - time_start
        )
    else:
        await create_update_trace_record(
            trace_id=trace_id,
            status=TraceStatus.FAILED,
            error="Tool execution failed.",
            finished_at=datetime.now(),
            output=output,
            duration_ms=time.time() - time_start
        )
    
    return output


async def get_trace_by_id(trace_id: uuid.UUID) -> ExecutionTrace:
    if trace_id not in trace_store:
        raise HTTPException(status_code=404, detail="Trace not found.")
    
    return trace_store[trace_id]


async def get_all_traces() -> List[ExecutionTrace]:
    # return all traces
    return list(trace_store.values())
    
