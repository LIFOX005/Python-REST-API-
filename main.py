from fastapi import FastAPI, HTTPException, Depends, Header, status
from typing import List
from database import get_connection, init_db
from schemas import TaskCreate, TaskResponse

app = FastAPI(
    title="Task Manager API",
    description="A structured REST API with SQLite storage and API key auth.",
    version="1.0.0",
)

init_db()

API_KEY = "super-secret-dev-key"

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

@app.get("/")
def health_check():
    return {"status": "running"}

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_api_key)])
def create_task(task: TaskCreate):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, completed) VALUES (?, ?)",
            (task.title, task.completed),
        )
        return {"id": cursor.lastrowid, **task.model_dump()}

@app.get("/tasks", response_model=List[TaskResponse], dependencies=[Depends(verify_api_key)])
def list_tasks():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM tasks").fetchall()
        return [dict(row) for row in rows]

@app.get("/tasks/{task_id}", response_model=TaskResponse, dependencies=[Depends(verify_api_key)])
def get_task(task_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Task not found")
        return dict(row)

@app.put("/tasks/{task_id}", response_model=TaskResponse, dependencies=[Depends(verify_api_key)])
def update_task(task_id: int, task: TaskCreate):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
            (task.title, task.completed, task_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        return {"id": task_id, **task.model_dump()}

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(verify_api_key)])
def delete_task(task_id: int):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")