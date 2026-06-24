from enum import Enum


class AnnouncementType(str, Enum):
    SERVICE = "SERVICE"
    PRODUCT = "PRODUCT"
    TELEMEDICINE = "TELEMEDICINE"
