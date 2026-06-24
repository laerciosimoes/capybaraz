from enum import Enum


class ConsentPurpose(str, Enum):
    PLATFORM_USAGE = "platform_usage"
    HEALTH_DATA_PROCESSING = "health_data_processing"
    LEAD_GENERATION = "lead_generation"
    MARKETING_COMMUNICATIONS = "marketing_communications"
