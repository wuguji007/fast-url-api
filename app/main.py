import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models, crud, schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener", version="1.0.0")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")


@app.post("/shorten", response_model=schemas.URLResponse, status_code=201)
def shorten_url(body: schemas.URLCreate, db: Session = Depends(get_db)):
    url_obj = crud.create_short_url(db, body.url)
    return schemas.URLResponse(
        short_code=url_obj.short_code,
        short_url=f"{BASE_URL}/{url_obj.short_code}",
        original=url_obj.original,
    )


@app.get("/info/{short_code}", response_model=schemas.URLInfo)
def url_info(short_code: str, db: Session = Depends(get_db)):
    url_obj = crud.get_url(db, short_code)
    if not url_obj:
        raise HTTPException(status_code=404, detail="Short code not found")
    return url_obj


@app.get("/{short_code}")
def redirect_to_url(short_code: str, db: Session = Depends(get_db)):
    url_obj = crud.get_url(db, short_code)
    if not url_obj:
        raise HTTPException(status_code=404, detail="Short code not found")
    crud.increment_click(db, url_obj)
    return RedirectResponse(url=url_obj.original, status_code=301)