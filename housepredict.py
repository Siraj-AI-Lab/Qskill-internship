import os
import pandas as pd
import numpy as np

script_dir = os.path.dirname(os.path.abspath(__file__))
files = os.listdir(script_dir)
print("Files in folder:", files)

# Automatically find the file that starts with "house_price"
target_file = None
for f in files:
    if f.lower().startswith('house_price'):
        target_file = f
        break

if target_file is None:
    print("ERROR: No file starting with 'house_price' found in this folder.")
else:
    file_path = os.path.join(script_dir, target_file)
    print("Using file:", file_path)

    if target_file.lower().endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    print(df.shape)
    print(df.head())
    print(df.columns.tolist())
    print(df.isnull().sum().sort_values(ascending=False))
    features = ['area', 'bedrooms', 'bathrooms', 'floors', 'age', 'distance',
            'garage', 'parking', 'garden', 'security', 'school_nearby',
            'hospital_nearby', 'shopping_mall_nearby', 'public_transport',
            'crime_rate', 'population_density', 'location', 'income_level']
target = 'price'

df = df[features + [target]]
df = pd.get_dummies(df, columns=['location', 'income_level'], drop_first=True)
X = df.drop('price', axis=1)
y = df['price']
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X_train, y_train)
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
y_pred = model.predict(X_test)
print("MAE:", mean_absolute_error(y_test, y_pred))
print("RMSE:", np.sqrt(mean_squared_error(y_test, y_pred)))
print("R² Score:", r2_score(y_test, y_pred))
import matplotlib.pyplot as plt
plt.scatter(y_test, y_pred, alpha=0.3)
plt.xlabel("Actual Price")
plt.ylabel("Predicted Price")
plt.title("Actual vs Predicted House Prices")
plt.plot([y.min(), y.max()], [y.min(), y.max()], color='red')
plt.show()
coeff_df = pd.DataFrame(model.coef_, X.columns, columns=['Coefficient']).sort_values('Coefficient', ascending=False)
print(coeff_df)
# Baseline: just area as a single feature
X_simple = df[['area']]
X_train_s, X_test_s, y_train_s, y_test_s = train_test_split(X_simple, y, test_size=0.2, random_state=42)

model_simple = LinearRegression()
model_simple.fit(X_train_s, y_train_s)
y_pred_simple = model_simple.predict(X_test_s)

print("Baseline R² (area only):", r2_score(y_test_s, y_pred_simple))
coeff_df = pd.DataFrame(model.coef_, X.columns, columns=['Coefficient']).sort_values('Coefficient', ascending=False)
print(coeff_df)
sample = X_test.iloc[[0]]
predicted = model.predict(sample)
actual = y_test.iloc[0]
print("Predicted:", predicted[0], " | Actual:", actual)