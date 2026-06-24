from enum import Enum


class ReportReason(str, Enum):
    SPAM = "SPAM"
    MISINFORMATION = "MISINFORMATION"
    HARASSMENT = "HARASSMENT"
    INAPPROPRIATE = "INAPPROPRIATE"
