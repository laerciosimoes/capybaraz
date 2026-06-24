from enum import Enum


class LeadStatus(str, Enum):
    NEW = "NEW"
    VIEWED = "VIEWED"
    CONTACTED = "CONTACTED"
    ANONYMOUS = "ANONYMOUS"
