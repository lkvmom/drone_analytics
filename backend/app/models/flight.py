# app/models/flight.py
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.database import Base

class Flight(Base):
    __tablename__ = 'flights'

    id = Column(Integer, primary_key=True, index=True)
    sid = Column(String, unique=True, index=True, nullable=False) 
    dep_datetime = Column(DateTime, nullable=False, index=True)
    arr_datetime = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Float, nullable=False)
    dep_lat = Column(Float, nullable=False)
    dep_lon = Column(Float, nullable=False)
    arr_lat = Column(Float, nullable=False)
    arr_lon = Column(Float, nullable=False)
    region_id = Column(Integer, ForeignKey('regions.id'), index=True, nullable=True)
    reg = Column(String, index=True)
    type = Column(String, default="BLA", index=True)

    __table_args__ = (
        Index('idx_flights_dep_coords', 'dep_lat', 'dep_lon'),
        Index('idx_flights_dep_datetime_region', 'dep_datetime', 'region_id'),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "sid": self.sid,
            "dep_datetime": self.dep_datetime.isoformat() if self.dep_datetime else None,
            "arr_datetime": self.arr_datetime.isoformat() if self.arr_datetime else None,
            "duration_minutes": float(self.duration_minutes) if self.duration_minutes is not None else None,
            "dep_lat": float(self.dep_lat) if self.dep_lat is not None else None,
            "dep_lon": float(self.dep_lon) if self.dep_lon is not None else None,
            "arr_lat": float(self.arr_lat) if self.arr_lat is not None else None,
            "arr_lon": float(self.arr_lon) if self.arr_lon is not None else None,
            "region_id": self.region_id,
            "reg": self.reg,
            "type": self.type,
        }

    def __repr__(self):
        return f"<Flight(sid='{self.sid}', dep_lat={self.dep_lat}, dep_lon={self.dep_lon})>"
