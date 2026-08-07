import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.database.models import AnalysisHistory


def save_history(dataset_name, action, details):

    db: Session = SessionLocal()

    history = AnalysisHistory(
        history_id=str(uuid.uuid4()),
        dataset_name=dataset_name,
        action=action,
        details=details,
        timestamp=datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    )

    db.add(history)
    db.commit()
    db.refresh(history)
    db.close()

    return history


def get_history():

    db: Session = SessionLocal()

    history = db.query(AnalysisHistory).all()

    db.close()

    return history