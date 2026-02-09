from enum import Enum

class UserStatus(str, Enum):
    NEW = "NEW"
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    PASSWORD_EXPIRED = "PASSWORD_EXPIRED"
    DELETED = "DELETED"
