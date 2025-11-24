import uuid
from typing import Optional, List, Dict 

class Task:
    """Representa un Elemento de Configuración (EC) o una tarea en el SGC."""
    def __init__(self, title: str, description: str, due_date: str, is_completed: bool = False, task_id: Optional[int] = None):
        
        self.id = task_id if task_id is not None else uuid.uuid4().int % 1000000
        self.title = title
        self.description = description
        self.due_date = due_date 
        self.is_completed = is_completed

    def __repr__(self):
        status = "Aprobada" if self.is_completed else "Pendiente"
        return f"EC(ID: {self.id}, Título: '{self.title}', Estado: {status}, Fecha Límite: {self.due_date})"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "is_completed": self.is_completed
        }
tasks: List[Task] = []
scm_logs: List[Dict] = []