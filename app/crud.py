import random, string
from sqlalchemy.orm import Session
from . import models

def _generate_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))

def create_short_url(db: Session, original_url: str) -> models.URL:
    code = _generate_code()
    while db.query(models.URL).filter_by(short_code=code).first():
        code = _generate_code()
    url_obj = models.URL(original=str(original_url), short_code=code)
    db.add(url_obj)
    db.commit()
    db.refresh(url_obj)
    return url_obj

def get_url(db: Session, code: str) -> models.URL | None:
    return db.query(models.URL).filter_by(short_code=code).first()

def increment_click(db: Session, url_obj: models.URL) -> None:
    url_obj.clicks += 1
    db.commit()