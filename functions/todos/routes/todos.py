from fastapi import APIRouter, HTTPException, Depends
from models.todo import TodoCreate, TodoUpdate
from middleware.auth_guard import get_current_user
from database.db import get_db

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.get("/")
def get_todos(current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM todos WHERE user_id = ? ORDER BY id DESC",
            (current_user["user_id"],)
        ).fetchall()
        todos = [
            {
                "id": str(r["id"]),
                "title": r["title"],
                "description": r["description"] or "",
                "is_completed": bool(r["is_completed"])
            }
            for r in rows
        ]
        return {"status": "success", "count": len(todos), "todos": todos}
    finally:
        conn.close()


@router.post("/", status_code=201)
def create_todo(todo: TodoCreate, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO todos (title, description, is_completed, user_id) VALUES (?, ?, 0, ?)",
            (todo.title, todo.description or "", current_user["user_id"])
        )
        conn.commit()
        return {
            "status": "success",
            "todo": {
                "id": str(cursor.lastrowid),
                "title": todo.title,
                "description": todo.description or "",
                "is_completed": False
            }
        }
    finally:
        conn.close()


@router.put("/{todo_id}")
def update_todo(
    todo_id: str,
    todo: TodoUpdate,
    current_user: dict = Depends(get_current_user)
):
    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT * FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, current_user["user_id"])
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Todo not found.")

        fields, values = [], []
        if todo.title is not None:
            fields.append("title = ?")
            values.append(todo.title)
        if todo.description is not None:
            fields.append("description = ?")
            values.append(todo.description)
        if todo.is_completed is not None:
            fields.append("is_completed = ?")
            values.append(1 if todo.is_completed else 0)

        if fields:
            values.extend([todo_id, current_user["user_id"]])
            conn.execute(
                f"UPDATE todos SET {', '.join(fields)} WHERE id = ? AND user_id = ?",
                values
            )
            conn.commit()

        updated = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()

        return {
            "status": "success",
            "todo": {
                "id": str(updated["id"]),
                "title": updated["title"],
                "description": updated["description"] or "",
                "is_completed": bool(updated["is_completed"])
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.delete("/{todo_id}")
def delete_todo(todo_id: str, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT id FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, current_user["user_id"])
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Todo not found.")

        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
        return {"status": "success", "message": "Todo deleted!"}
    finally:
        conn.close()