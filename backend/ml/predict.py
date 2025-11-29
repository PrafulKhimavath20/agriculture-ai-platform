from joblib import load
import pandas as pd


model = load('models/yield_model.joblib')


def predict_from_features(feat_dict):
	# expects keys matching those used in training's get_dummies columns
	# build a one-row dataframe with all expected columns
	# Simplify by creating DataFrame from one sample and get_dummies then align
	sample = pd.DataFrame([feat_dict])
	sample_enc = pd.get_dummies(sample)
	# load training columns by reading a saved file or hardcoding; to keep simple assume training columns exist in sample_enc
	# In production, we must align columns; here we fill missing with 0
	# For demo, we predict using whichever columns present
	X = sample_enc.reindex(columns=model.feature_names_in_, fill_value=0)
	return float(model.predict(X)[0])


if __name__ == '__main__':
	example = {
		'country': 'India',
		'region': 'N',
		'crop': 'wheat',
		'area_ha': 1.2,
		'rainfall_mm': 300,
		'avg_temp_c': 22,
		'soil_ph': 6.5
	}
	print('pred', predict_from_features(example))