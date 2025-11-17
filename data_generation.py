import pandas as pd
import numpy as np

# Number of users and transactions
n_users = 100
n_transactions = 2000

# Generate user IDs
user_ids = [f'U{i:03d}' for i in range(1, n_users+1)]

# Transaction dataset
transactions = pd.DataFrame({
    'transaction_id': range(1, n_transactions+1),
    'user_id': np.random.choice(user_ids, n_transactions),
    'amount': np.random.uniform(10, 5000, n_transactions),
    'merchant': np.random.choice(['Amazon', 'Flipkart', 'Gpay', 'PhonePe'], n_transactions),
    'device': np.random.choice(['mobile', 'desktop'], n_transactions),
    'location': np.random.choice(['Delhi', 'Mumbai', 'Chennai', 'Bangalore'], n_transactions),
    'is_fraud': np.random.choice([0,1], n_transactions, p=[0.95,0.05])
})

transactions.to_csv('data/transactions.csv', index=False)

# Behavioral / emotional features per user
behavior = pd.DataFrame({
    'user_id': user_ids,
    'avg_amount': np.random.uniform(50, 2000, n_users),
    'hesitation_time': np.random.uniform(1, 15, n_users),      # seconds
    'retry_count': np.random.randint(0, 5, n_users),
    'impulsiveness_index': np.random.uniform(0,1,n_users),
    'device_switch_entropy': np.random.uniform(0,1,n_users)
})

behavior.to_csv('data/user_behavior.csv', index=False)
print("Synthetic datasets created!")
