from pydantic import BaseModel
import pydantic
from typing import Optional, Dict
from datetime import date


class FieldCreate(BaseModel):
	country: str
	region: str
	crop: str
	area_ha: float
	sowing_date: date
	harvest_date: Optional[date]
	weather_json: Optional[Dict]


# Support both pydantic v1 and v2 model configs
_pv = getattr(pydantic, "__version__", "1.0")
try:
	_pv_major = int(_pv.split(".")[0])
except Exception:
	_pv_major = 1

if _pv_major >= 2:
	class FieldOut(FieldCreate):
		id: int
		yield_est: Optional[float]
		created_at: Optional[str]

		model_config = {"from_attributes": True}

else:
	class FieldOut(FieldCreate):
		id: int
		yield_est: Optional[float]
		created_at: Optional[str]

		class Config:
			orm_mode = True


class PredictRequest(BaseModel):
	country: str
	region: str
	crop: str
	area_ha: float
	features: Dict


class PredictResponse(BaseModel):
	predicted_yield: float
	details: Dict