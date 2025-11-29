from sqlalchemy import Column, Integer, String, Float, Date, JSON, TIMESTAMP, text
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()


class Field(Base):
	__tablename__ = 'fields'
	id = Column(Integer, primary_key=True, index=True)
	country = Column(String)
	region = Column(String)
	crop = Column(String)
	area_ha = Column(Float)
	sowing_date = Column(Date)
	harvest_date = Column(Date)
	weather_json = Column(JSON)
	yield_est = Column(Float)
	created_at = Column(TIMESTAMP, server_default=text('now()'))