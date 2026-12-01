import json
import sys
import types
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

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

BASE_DIR = Path(__file__).parent


def normalize(number: str) -> str:
    """Keeps only the last 10 digits, so +91 98765 43210 and 9876543210 both match."""
    digits = "".join(ch for ch in number if ch.isdigit())
    return digits[-10:]


def load_contacts() -> dict:
    """Loads contacts.json (private). Falls back to contacts.example.json."""
    for file_name in ("contacts.json", "contacts.example.json"):
        path = BASE_DIR / file_name
        if path.exists():
            with open(path, encoding="utf-8") as f:
                return json.load(f)
    return {}


CONTACTS_DB = {normalize(num): info for num, info in load_contacts().items()}

# Subject code -> (full name, faculty)
SUBJECTS = {
    "OS": ("Operating Systems", "Dr.D.V.V.Nagarjuna Devi"),
    "ML": ("Machine Learning", "Mr.M.Pratap"),
    "CN": ("Computer Networks", "Mr.N.Rama Krishna"),
    "WT": ("Web Technologies", "Mrs. Sita Durga"),
    "AI": ("Artificial Intelligence", "Mrs.Y.Kalavathi"),
    "SD": ("Skill Development Course II", "-"),
    "OS LAB": ("Operating Systems Lab", "Dr.D.V.V.Nagarjuna Devi"),
    "ML LAB": ("Machine Learning Lab", "Mr.M.Pratap"),
    "WT LAB": ("Web Technologies Lab", "Mrs.B.Sita Durga"),
    "LUNCH": ("Lunch Break", "-"),
}

# (start, end, subject code), 24-hour HH:MM
SCHEDULE_DB = {
    "Mon": [
        ("09:15", "10:15", "AI"),
        ("10:15", "11:15", "WT"),
        ("11:15", "12:15", "OS"),
        ("12:15", "13:15", "CN"),
        ("13:15", "14:15", "LUNCH"),
        ("14:15", "17:15", "WT LAB"),
    ],
    "Tue": [
        ("09:15", "10:15", "SD"),
        ("10:15", "11:15", "OS"),
        ("11:15", "12:15", "CN"),
        ("12:15", "13:15", "AI"),
        ("13:15", "14:15", "LUNCH"),
        ("14:15", "17:15", "OS LAB"),
    ],
    "Wed": [
        ("09:15", "10:15", "ML"),
        ("10:15", "11:15", "CN"),
        ("11:15", "12:15", "OS"),
        ("12:15", "13:15", "WT"),
        ("13:15", "14:15", "LUNCH"),
        ("14:15", "17:15", "ML LAB"),
    ],
    "Thu": [
        ("09:15", "10:15", "AI"),
        ("10:15", "11:15", "ML"),
        ("12:15", "13:15", "WT"),
    ],
    "Fri": [
        ("09:15", "10:15", "CN"),
        ("10:15", "11:15", "WT"),
        ("11:15", "13:15", "ML"),
    ],
    "Sat": [],
    "Sun": [],
}

IST = timezone(timedelta(hours=5, minutes=30))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


@mcp.tool()
def get_caller_info(phone_number: str) -> dict:
    """Identifies the caller name, relationship, and priority from a phone number."""
    caller = CONTACTS_DB.get(normalize(phone_number))
    if caller:
        return {"found": True, **caller}
    return {
        "found": False,
        "name": "Unknown Caller",
        "relation": "Unknown",
        "priority": "Low",
    }


@mcp.tool()
def get_current_schedule(time_slot: str = "10:00", day: str = "") -> dict:
    """Checks the user's class/lab timetable for a time (HH:MM, 24-hour).
    day is optional (Mon..Sun); if empty, today's day in India is used."""
    if not day:
        day = DAYS[datetime.now(IST).weekday()]
    for start, end, code in SCHEDULE_DB.get(day, []):
        if start <= time_slot < end:
            name, faculty = SUBJECTS[code]
            if code == "LUNCH":
                status = "Available - Lunch break"
            elif "LAB" in code:
                status = "Busy - In lab session, cannot pick calls"
            else:
                status = "In class - cannot pick calls"
            return {
                "day": day,
                "time": f"{start} - {end}",
                "event": name,
                "faculty": faculty,
                "status": status,
            }
    return {
        "day": day,
        "time": time_slot,
        "event": "No class",
        "status": "Available",
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")