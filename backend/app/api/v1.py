from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import FieldCreate, FieldOut, PredictRequest, PredictResponse
from app.database import get_session
from app import crud, utils


router = APIRouter(prefix='/v1')


@router.post('/fields', response_model=FieldOut)
async def create_field(field: FieldCreate, db: AsyncSession = Depends(get_session)):
	created = await crud.create_field(db, field)
	return created


@router.get('/fields', response_model=list[FieldOut])
async def list_fields(db: AsyncSession = Depends(get_session)):
	return await crud.get_fields(db)


@router.post('/predict', response_model=PredictResponse)
async def predict(req: PredictRequest):
	model = utils.load_model()
	if not model:
		raise HTTPException(503, 'Model not available. Please train the model first.')
	# assume model expects a flat feature vector; user passes features dict
	feat = [req.features.get(k, 0) for k in sorted(req.features.keys())]
	pred = float(model.predict([feat])[0])
	return PredictResponse(predicted_yield=pred, details={'used_features': list(req.features.keys())})