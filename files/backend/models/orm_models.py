from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.orm import declarative_base, relationship
import datetime

Base = declarative_base()

class ResearchDocument(Base):
    __tablename__ = "research_documents"
    id = Column(Integer, primary_key=True)
    ticker = Column(String, index=True)
    document_name = Column(String)
    upload_time = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default="new")

class IngestionLog(Base):
    __tablename__ = "ingestion_logs"
    id = Column(Integer, primary_key=True)
    doc_id = Column(Integer, ForeignKey("research_documents.id"))
    status = Column(String)
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    document = relationship("ResearchDocument", back_populates="logs")

ResearchDocument.logs = relationship("IngestionLog", order_by=IngestionLog.id, back_populates="document")