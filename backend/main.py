from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from datetime import datetime

app=FastAPI(title="My Notes API")

notes=[]
next_id=1

class NotesRequest(BaseModel):
    title : str
    content : str

class NotesUpdate(BaseModel):
    title:str
    content:str

@app.get("/")
def home():
    return {"message" : " Notes API is running"}

@app.post("/notes")
def add_notes(req:NotesRequest):
    global next_id
    note = {
    "id": next_id,
    "title": req.title,
    "content": req.content,
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    notes.append(note)
    next_id+=1
    return note

@app.get("/notes")
def get_notes():
    return {"notes":notes}

@app.get("/notes/{note_id}")
def get_note_by_id(note_id: int):
    for n in notes:
        if n["id"]==note_id:
            return n
    
    raise HTTPException(status_code=404, detail="Note Not Found")

@app.put("/notes/{note_id}")
def update_note(note_id:int, msg:NotesUpdate):
    for note in notes:
        if note["id"]==note_id:
            note["title"]=msg.title
            note["content"]=msg.content
            note["updated at"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return note
    
    raise HTTPException(status_code=404, detail="Note not found")

@app.delete("/notes/{note_id}")
def delete_node(note_id:int):
    for i,n in enumerate(notes):
        if n["id"]==note_id:
            notes.pop(i)
            return {"message": "Note Deleted"}
    

    raise HTTPException(status_code=404, detail="Note not found")
