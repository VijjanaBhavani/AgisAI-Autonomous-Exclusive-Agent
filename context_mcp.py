import sys
import types
import uuid

mock_uuid = types.ModuleType("uuid_utils")
mock_compat = types.ModuleType("uuid_utils.compat")
mock_compat.uuid7 = uuid.uuid4
mock_uuid.compat = mock_compat
sys.modules["uuid_utils"] = mock_uuid
sys.modules["uuid_utils.compat"] = mock_compat

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer

mcp = MCPServer("AgisAI-Context-Server")

CONTACTS_DB = {
    "+919876543210": {
        "name": "Dr. Ramesh (HOD)",
        "relation": "Professor",
        "priority": "High",
    },
    "+919123456789": {
        "name": "Amma",
        "relation": "Family",
        "priority": "Critical",
    },
    "+919988776655": {
        "name": "Karthik",
        "relation": "Close Friend",
        "priority": "Normal",
    },
}

SCHEDULE_DB = [
    {
        "time": "09:00 - 11:00",
        "event": "Machine Learning Lab Exam",
        "status": "Busy - Cannot pick calls",
    },
    {
        "time": "11:00 - 13:00",
        "event": "Data Structures Lecture",
        "status": "In Class",
    },
    {
        "time": "13:00 - 14:00",
        "event": "Lunch Break",
        "status": "Available",
    },
    {
        "time": "14:00 - 17:00",
        "event": "Deep Learning Workshop",
        "status": "Busy",
    },
]


@mcp.tool()
def get_caller_info(phone_number: str) -> dict:
    """Identifies the caller name, relationship, and priority from a phone number."""
    caller = CONTACTS_DB.get(phone_number)
    if caller:
        return {"found": True, **caller}
    return {
        "found": False,
        "name": "Unknown Caller",
        "relation": "Unknown",
        "priority": "Low",
    }


@mcp.tool()
def get_current_schedule(time_slot: str = "10:00") -> dict:
    """Checks the user's current calendar activity and availability for a given time (HH:MM)."""
    for item in SCHEDULE_DB:
        start, end = item["time"].split(" - ")
        if start <= time_slot <= end:
            return item
    return {
        "time": time_slot,
        "event": "Free Time",
        "status": "Available",
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")