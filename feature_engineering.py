import pandas as pd
import numpy as np

# Load datasets
transactions = pd.read_csv('data/transactions.csv')
behavior = pd.read_csv('data/user_behavior.csv')

# Merge datasets
data = pd.merge(transactions, behavior, on='user_id')

# Behavioral deviation
data['behavioral_deviation'] = (
    abs(data['amount'] - data['avg_amount']) / data['avg_amount'] +
    data['hesitation_time'] / data['hesitation_time'].max()
)

# One-hot encode categorical features
data = pd.get_dummies(data, columns=['merchant','device','location'])
data.to_csv('data/processed_data.csv', index=False)
print("Feature engineering completed!")
