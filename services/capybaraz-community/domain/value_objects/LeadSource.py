from enum import Enum


class LeadSource(str, Enum):
    ANSWER = "ANSWER"
    ANNOUNCEMENT_CLICK = "ANNOUNCEMENT_CLICK"
