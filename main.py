from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import engine
from models import Base, User, Note
from schemas import UserCreate, Token, NoteCreate, NoteOut
from auth import get_db, hash_password, verify_password, create_access_token, get_current_user

app = FastAPI(title="Notes API")

Base.metadata.create_all(bind=engine)

# --- РЕГИСТРАЦИЯ ---
@app.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email уже используется")
    
    new_user = User(
        email=user.email,
        hashed_password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    token = create_access_token({"sub": new_user.email})
    return {"access_token": token, "token_type": "bearer"}

# --- ВХОД ---
@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    
    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}

# --- СОЗДАНИЕ ЗАМЕТКИ ---
@app.post("/notes", response_model=NoteOut)
def create_note(note: NoteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_note = Note(title=note.title, content=note.content, user_id=current_user.id)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note

# --- ПОЛУЧЕНИЕ ЗАМЕТОК ---
@app.get("/notes")
def get_notes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notes = db.query(Note).filter(Note.user_id == current_user.id).all()
    return notes

# --- ПОЛУЧЕНИЕ ОДНОЙ ЗАМЕТКИ ---
@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    if note.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша заметка")
    return note

# --- ОБНОВЛЕНИЕ ЗАМЕТКИ ---
@app.put("/notes/{note_id}", response_model=NoteOut)
def update_note(note_id: int, note_update: NoteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    if note.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша заметка")
    
    note.title = note_update.title
    note.content = note_update.content
    db.commit()
    db.refresh(note)
    return note

# --- УДАЛЕНИЕ ЗАМЕТКИ ---
@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    if note.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша заметка")
    
    db.delete(note)
    db.commit()
    return {"message": "Заметка удалена"}

# --- СТАТИКА И ГЛАВНАЯ СТРАНИЦА ---
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    return templates.TemplateResponse(request, "index.html")