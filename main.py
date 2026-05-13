from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

import models
import schemas

from database import engine, SessionLocal

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET ALL BOOKS
@app.get("/books", response_model=list[schemas.BookResponse])
def get_books(db: Session = Depends(get_db)):
    return db.query(models.Book).all()

# GET SINGLE BOOK
@app.get("/books/{id}", response_model=schemas.BookResponse)
def get_book(id: int, db: Session = Depends(get_db)):

    book = db.query(models.Book).filter(models.Book.id == id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book

# CREATE BOOK
@app.post("/books", response_model=schemas.BookResponse)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):

    new_book = models.Book(
        title=book.title,
        author=book.author
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book

# UPDATE BOOK
@app.put("/books/{id}", response_model=schemas.BookResponse)
def update_book(
    id: int,
    updated_book: schemas.BookCreate,
    db: Session = Depends(get_db)
):

    book = db.query(models.Book).filter(models.Book.id == id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    book.title = updated_book.title
    book.author = updated_book.author

    db.commit()
    db.refresh(book)

    return book
@app.delete("/books/{id}")
def delete_book(id: int, db: Session = Depends(get_db)):

    book = db.query(models.Book).filter(models.Book.id == id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}