from sqlalchemy import Column, String, Integer
from app.database.database import Base


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    history_id = Column(String, unique=True, index=True)
    dataset_name = Column(String)
    action = Column(String)
    details = Column(String)
    timestamp = Column(String)