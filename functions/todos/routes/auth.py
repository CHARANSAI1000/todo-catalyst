from fastapi import APIRouter, HTTPException
from models.user import UserRegister, UserLogin
from middleware.auth_guard import hash_password, verify_password, create_token
from database.db import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201)
def register(user: UserRegister):
    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?", (user.email,)
        ).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered.")

        hashed = hash_password(user.password)
        cursor = conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (user.name, user.email, hashed)
        )
        conn.commit()
        user_id = str(cursor.lastrowid)
        token = create_token(user_id, user.email)

        return {
            "status": "success",
            "access_token": token,
            "token_type": "bearer",
            "user": {"id": user_id, "name": user.name, "email": user.email}
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.post("/login")
def login(credentials: UserLogin):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (credentials.email,)
        ).fetchone()

        if not row or not verify_password(credentials.password, row["password"]):
            raise HTTPException(status_code=401, detail="Invalid email or password.")

        user_id = str(row["id"])
        token = create_token(user_id, credentials.email)

        return {
            "status": "success",
            "access_token": token,
            "token_type": "bearer",
            "user": {"id": user_id, "name": row["name"], "email": credentials.email}
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()