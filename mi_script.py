import datetime
import uuid
from typing import List, Dict, Optional

# =======================================================
# DATA LAYER / Model (Simulación de Componentes de Configuración)
# =======================================================

class Task:
    """Representa un Elemento de Configuración (EC) o una tarea en el SGC."""
    # Nota: El orden ha sido ajustado para claridad, poniendo ID y estado al final
    def __init__(self, title: str, description: str, due_date: str, is_completed: bool = False, task_id: Optional[int] = None):
        # Genera un ID si no se proporciona
        self.id = task_id if task_id is not None else uuid.uuid4().int % 1000000 
        self.title = title
        self.description = description
        self.due_date = due_date # Formato 'YYYY-MM-DD'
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

# Simulación de la base de datos de tareas (El estado inicial de las tareas del HTML)
tasks: List[Task] = [
    # --- CORRECCIÓN APLICADA AQUÍ: Se usa 'task_id' para el ID y 'is_completed=True' nombrado ---
    Task(
        title="Planificar reunión de ACS", 
        description="Preparar la agenda y los roles.", 
        due_date=datetime.date.today().isoformat(),
        task_id=1, 
        is_completed=False # No es necesario, pero lo dejamos explícito
    ),
    Task(
        title="Implementar login de usuario", 
        description="Crear la vista y el controlador para autenticación.", 
        due_date=(datetime.date.today() + datetime.timedelta(days=3)).isoformat(),
        task_id=2,
        is_completed=False
    ),
    Task(
        title="Revisar estilos de la UI (COMPLETADO)", 
        description="Asegurar que el diseño sea responsive.", 
        due_date=(datetime.date.today() + datetime.timedelta(days=5)).isoformat(),
        task_id=3,
        is_completed=True # ¡CORREGIDO! Ahora solo se pasa una vez.
    )
]

scm_logs: List[Dict] = []


# =======================================================
# BUSINESS LOGIC LAYER (BLL) - Principios de ACS
# =======================================================

class TaskValidatorBLL:
    """BLL: Validación de la propuesta de Elemento de Configuración."""
    @staticmethod
    def validate_new_task(title: str, due_date: str) -> Dict:
        if not title or not due_date:
            return {"success": False, "message": 'El título y la fecha límite son obligatorios.'}
        
        try:
            due = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
        except ValueError:
            return {"success": False, "message": 'Formato de fecha límite inválido.'}

        today = datetime.date.today()

        if due < today:
            return {"success": False, "message": 'La fecha límite no puede ser en el pasado. ¡La planificación debe ser futura!'}
        
        return {"success": True}

class SCM_LoggerBLL:
    """BLL: Simulación del Registro de Acciones de ACS/SCM (Similar a un Commit/Changelog)."""
    @staticmethod
    def log_action(role: str, action: str, justification: str, task_title: str):
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = {
            "timestamp": timestamp,
            "role": role,
            "action": action,
            "justification": justification,
            "task_title": task_title
        }
        print(f"[ACS  Commit] [{timestamp}] **{role}** | **{action}**: {task_title} | *Justificación:* {justification} - mi_script.py:97")
        scm_logs.insert(0, log_entry) 

# =======================================================
# CONTROL LAYER (Gestión de Elementos de Configuración)
# =======================================================

def add_task(title: str, description: str, due_date: str) -> Optional[Task]:
    """Añade un nuevo Elemento de Configuración al sistema."""
    validation_result = TaskValidatorBLL.validate_new_task(title, due_date)

    if not validation_result["success"]:
        print(f"ERROR al añadir EC: {validation_result['message']} - mi_script.py:109")
        return None

    new_task = Task(title, description or 'Sin justificación detallada.', due_date)
    tasks.append(new_task)
    
    SCM_LoggerBLL.log_action(
        'Desarrollador/Integrante', 
        'Añadir Elemento de Configuración (EC)', 
        new_task.description, 
        new_task.title
    )
    return new_task

def toggle_completion(task_id: int) -> Optional[Task]:
    """Cambia el estado de un Elemento de Configuración (Aprobar o Reabrir)."""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        print(f"ERROR: No se encontró el EC con ID {task_id} - mi_script.py:127")
        return None

    task.is_completed = not task.is_completed

    status = 'Completada (Línea Base Aprobada)' if task.is_completed else 'Reabierta para Ajuste'
    role = 'Gestor de Configuración' if task.is_completed else 'Tester/Desarrollador'

    SCM_LoggerBLL.log_action(
        role, 
        f'EC marcada como {status}', 
        f'Cambio de estado del Elemento de Configuración (ID {task_id}).', 
        task.title
    )
    return task

def delete_task(task_id: int) -> Optional[Task]:
    """Elimina un Elemento de Configuración."""
    global tasks
    task_to_delete = next((t for t in tasks if t.id == task_id), None)

    if not task_to_delete:
        print(f"ERROR: No se encontró el EC con ID {task_id} - mi_script.py:149")
        return None

    print(f"ADVERTENCIA: Eliminando Elemento de Configuración EC #{task_id}: {task_to_delete.title} - mi_script.py:152")

    tasks = [t for t in tasks if t.id != task_id]
    
    SCM_LoggerBLL.log_action(
        'Gestor de Configuración', 
        'Eliminar Elemento de Configuración (EC)', 
        f'Eliminación permanente del EC por decisión del equipo.', 
        task_to_delete.title
    )
    return task_to_delete

def get_filtered_tasks(filter_type: str = 'all') -> List[Task]:
    """Devuelve la lista de tareas filtradas y ordenadas."""
    if filter_type == 'pending':
        filtered_tasks = [t for t in tasks if not t.is_completed]
    elif filter_type == 'completed':
        filtered_tasks = [t for t in tasks if t.is_completed]
    else:
        filtered_tasks = tasks

    filtered_tasks.sort(key=lambda t: (t.is_completed, t.due_date))
    
    return filtered_tasks

# =======================================================
# Simulación de Uso y Estado Inicial
# =======================================================

# Inicialización
SCM_LoggerBLL.log_action('Sistema ACS', 'Inicialización de Línea Base', 'Carga de los Elementos de Configuración iniciales (Línea Base 3.0).', 'N/A')

# Ejemplo de uso:
print("\n EJEMPLO DE USO - mi_script.py:185")
new_task = add_task("Diseñar API de Productos", "Definir endpoints y modelos de datos.", "2025-12-01")

if new_task:
    print(f"\nEC Añadido: {new_task} - mi_script.py:189")
    
    # Aprobar el EC 2
    approved_task = toggle_completion(2)
    print(f"\nEC Actualizado: {approved_task} - mi_script.py:193")
    
    # Eliminar el EC 3
    deleted_task = delete_task(3)
    if deleted_task:
        print(f"\nEC Eliminado: {deleted_task.title} - mi_script.py:198")
    
    # Mostrar tareas pendientes
    pending = get_filtered_tasks('pending')
    print("\n ECs Pendientes - mi_script.py:202")
    for t in pending:
        print(t)
        
    # Mostrar el historial de logs SCM
    print("\n Registro de Versiones SCM (Últimos 3) - mi_script.py:207")
    for log in scm_logs[:3]:
        print(f"> {log['action']} | {log['task_title']} | Rol: {log['role']} - mi_script.py:209")