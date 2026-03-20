# in-memory database

# Registry
tool_registry = {} # main db for tool registry
tool_name_unique_index = set() # index to ensure unique tool names

# Trace store
trace_store = {} # main db for execution traces
