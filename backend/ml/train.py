from data_utils import load_sample_dataset, prepare_xy
from sklearn.ensemble import RandomForestRegressor
from joblib import dump
from pathlib import Path


MODEL_DIR = Path('models')
MODEL_DIR.mkdir(parents=True, exist_ok=True)


if __name__ == '__main__':
	df = load_sample_dataset()
	X_train, X_test, y_train, y_test = prepare_xy(df)
	model = RandomForestRegressor(n_estimators=100, random_state=42)
	model.fit(X_train, y_train)
	print('train score', model.score(X_train, y_train))
	print('test score', model.score(X_test, y_test))
	dump(model, MODEL_DIR / 'yield_model.joblib')
	print('saved model to', MODEL_DIR / 'yield_model.joblib')