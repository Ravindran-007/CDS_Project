import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, roc_auc_score

# Load processed data
data = pd.read_csv('data/processed_data.csv')
X = data.drop(columns=['transaction_id','user_id','is_fraud'])
y = data['is_fraud']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train DecisionTree
model = DecisionTreeClassifier(criterion='entropy', max_depth=6)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred))
print("ROC-AUC:", roc_auc_score(y_test, y_pred))

# Save model for later use
import joblib
joblib.dump(model, 'src/cds_model.pkl')
print("Model saved!")
