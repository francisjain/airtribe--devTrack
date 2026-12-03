from abc import ABC, abstractmethod
from datetime import datetime

class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return {
            key: value
            for key, value in self.__dict__.items()
        }


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if not self.name:
            raise ValueError('Name cannot be empty')
        if '@' not in self.email:
            raise ValueError('Invalid email')


class Issue(BaseEntity):

    VALID_STATUSES = ("open", "in_progress", "resolved", "closed")
    VALID_PRIORITIES = ("low", "medium", "high", "critical")

    def __init__(self, id, title, description, status, priority, reporter_id, created_at=None):
        self.id = id
        self.title = title  # - short summary
        self.description = description  # - full details
        self.status = status  # - one of: open, in_progress, resolved, closed
        self.priority = priority  # - one of: low, medium, high, critical
        self.reporter_id = reporter_id  # - ID of the Reporter who filed this
        self.created_at = created_at or str(datetime.now())  # - o

    def validate(self):
        if not self.title:
            raise ValueError('Title cannot be empty')
        if self.status not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{self.status}'. Must be one of: {', '.join(self.VALID_STATUSES)}")
        if not self.priority in self.VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{self.priority}'. Must be one of: {', '.join(self.VALID_PRIORITIES)}")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
