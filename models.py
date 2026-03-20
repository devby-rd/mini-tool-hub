import datetime
import uuid

from enum import Enum
from pydantic import BaseModel


'''
Registry Tools
'''
class ToolRegistryBase(BaseModel):
    name: str
    description: str

class ToolRegistryCreate(ToolRegistryBase):
    pass

class ToolRegistryResponse(ToolRegistryBase):
    id: uuid.UUID
    description: str
    created_at: datetime.datetime = datetime.datetime.now()


'''
ExecutionTrace Store
'''
class TraceStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class ExecutionTrace(BaseModel):
    trace_id: uuid.UUID
    tool_id: uuid.UUID
    tool_name: str
    status: TraceStatus
    input_params: dict
    output: dict | None = None
    error: str | None = None
    started_at: datetime.datetime | None = None
    finished_at: datetime.datetime | None = None
    duration_ms: float | None = None

    