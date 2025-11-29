from sqlalchemy import select
from app.models import Field
from app.schemas import FieldCreate


async def create_field(db, field: FieldCreate):
	db_field = Field(**field.dict())
	db.add(db_field)
	await db.flush()
	await db.commit()
	await db.refresh(db_field)
	return db_field


async def get_fields(db):
	q = await db.execute(select(Field))
	return q.scalars().all()