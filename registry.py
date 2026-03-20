from datetime import datetime
from typing import List
import uuid

from db import tool_registry, tool_name_unique_index
from fastapi import HTTPException

from models import (
    ToolRegistryCreate,
    ToolRegistryResponse,
)


async def create_registry(registry_data: ToolRegistryCreate) -> ToolRegistryResponse:
    name = registry_data.name

    if name.strip() == "":
        raise HTTPException(status_code=400, detail="Tool registry name cannot be empty.")

    # check name uniqueness
    if name in tool_name_unique_index:
        raise HTTPException(status_code=409, detail="Tool registry with this name already exists.")
    
    # create uuid for the new registry
    id = uuid.uuid4()

    # save to db
    tool_registry[id] = ToolRegistryResponse(
        id=id,
        name=name,
        description=registry_data.description,
        created_at=datetime.now()
    )
    tool_name_unique_index.add(name)

    return tool_registry[id]


async def get_registry_by_id(tool_id: uuid.UUID) -> ToolRegistryResponse:
    # check if tool_id is valid uuid
    if tool_id not in tool_registry:
        raise HTTPException(status_code=404, detail="Tool registry not found.")
    return tool_registry[tool_id]


async def get_all_registries() -> List[ToolRegistryResponse]:
    # return all registry tools
    return list(tool_registry.values())


async def delete_registry_by_id(tool_id: uuid.UUID) -> ToolRegistryResponse:
    if tool_id not in tool_registry:
        raise HTTPException(status_code=404, detail="Tool registry not found.")
    
    # remove from db and unique index
    registry = tool_registry.pop(tool_id)
    tool_name_unique_index.remove(registry.name)

    return registry
