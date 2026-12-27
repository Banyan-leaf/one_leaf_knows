from system.storage.database import NetworkSession
from system.storage.models import TaskLog

class TaskRepository:
    def log(self, task_name: str, status: str, detail: str = None):
        session = NetworkSession()
        try:
            log = TaskLog(task_name=task_name, status=status, detail=detail)
            session.add(log)
            session.commit()
        finally:
            session.close()