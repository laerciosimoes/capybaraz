from enum import Enum


class SubscriptionTier(str, Enum):
    NONE = "NONE"
    STARTER = "STARTER"
    PRO = "PRO"
    CLINIC = "CLINIC"
