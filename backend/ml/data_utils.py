import pandas as pd
import numpy as np

def train_test_split(X, y, test_size=0.25, random_state=None, shuffle=True):
	"""
	Minimal replacement for sklearn.model_selection.train_test_split.
	Returns: X_train, X_test, y_train, y_test
	Works with pandas DataFrame/Series and numpy arrays.
	"""
	n = len(y)
	if isinstance(test_size, float):
		test_n = int(n * test_size)
	else:
		test_n = int(test_size)

	indices = np.arange(n)
	if shuffle:
		rs = np.random.RandomState(random_state)
		rs.shuffle(indices)

	test_idx = indices[:test_n]
	train_idx = indices[test_n:]

	def _index(obj, idx):
		if hasattr(obj, "iloc"):
			return obj.iloc[idx]
		else:
			return obj[idx]

	X_train = _index(X, train_idx)
	X_test = _index(X, test_idx)
	y_train = _index(y, train_idx)
	y_test = _index(y, test_idx)

	return X_train, X_test, y_train, y_test


def load_sample_dataset(path=None):
	# Generate a small synthetic dataset for demonstration
	import numpy as np
	np.random.seed(0)
	n = 500
	df = pd.DataFrame({
		'country': np.random.choice(['India','USA','Brazil','Kenya'], n),
		'region': np.random.choice(['N','S','E','W'], n),
		'crop': np.random.choice(['wheat','maize','rice','soy'], n),
		'area_ha': np.random.rand(n)*5 + 0.1,
		'rainfall_mm': np.random.rand(n)*400,
		'avg_temp_c': np.random.rand(n)*25 + 5,
		'soil_ph': 5 + np.random.rand(n)*3,
	})
	# synthetic yield (t/ha)
	df['yield_t_ha'] = (df['area_ha']*0.1 + df['rainfall_mm']*0.002 - (df['avg_temp_c']-20)*0.01 + (7-df['soil_ph'])*0.02)
	df['yield_t_ha'] += np.random.randn(n)*0.1
	return df




def prepare_xy(df):
	# simple encoding: one-hot for categorical
	X = pd.get_dummies(df[['country','region','crop','area_ha','rainfall_mm','avg_temp_c','soil_ph']], drop_first=True)
	y = df['yield_t_ha']
	return train_test_split(X, y, test_size=0.15, random_state=42)