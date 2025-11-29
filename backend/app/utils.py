import os
import joblib
from pathlib import Path


MODEL_DIR = Path(os.getenv('MODEL_DIR', '/ml/models'))
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def load_model(name='yield_model.joblib'):
	path = MODEL_DIR / name
	if path.exists():
		return joblib.load(path)
	return None


def save_model(model, name='yield_model.joblib'):
	path = MODEL_DIR / name
	joblib.dump(model, path)
	return str(path)