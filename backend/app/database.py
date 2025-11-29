import os
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


# If user provides DATABASE_URL env var use it (likely Postgres). Otherwise fall back
# to a local sqlite database for quick development/testing.
env_db = os.getenv('DATABASE_URL')
if env_db:
	DATABASE_URL = env_db
else:
	db_path = Path(os.getenv('SQLITE_PATH', './agri.db'))
	# ensure parent dir exists
	if db_path.parent and not db_path.parent.exists():
		db_path.parent.mkdir(parents=True, exist_ok=True)
	DATABASE_URL = f'sqlite+aiosqlite:///{db_path}'


engine = create_async_engine(DATABASE_URL, future=True, echo=False)
AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session():
	async with AsyncSessionLocal() as session:
		yield session