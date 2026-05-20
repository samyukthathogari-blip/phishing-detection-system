import pandas as pd
import re
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
import matplotlib.pyplot as plt

# Load dataset
data = pd.read_csv("emails.csv")

# Feature extraction
def extract_features(email):

    features = {}

    # Count URLs
    features['url_count'] = len(
        re.findall(r'http[s]?://', email)
    )

    # Suspicious keywords
    suspicious_words = [
        'verify',
        'password',
        'bank',
        'urgent',
        'login',
        'secure',
        'account'
    ]

    features['suspicious_count'] = sum(
        word in email.lower()
        for word in suspicious_words
    )

    return features

# Extract features
feature_df = data['text_combined'].apply(
    lambda x: pd.Series(extract_features(x))
)

# TF-IDF vectorizer
vectorizer = TfidfVectorizer(max_features=500)

X_text = vectorizer.fit_transform(data['text_combined'])
# Combine features
X = np.hstack((
    X_text.toarray(),
    feature_df.values
))

# Labels
y = data['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Train model
model = LogisticRegression()

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy:", accuracy)

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)

print("Confusion Matrix:")
print(cm)

# Save model
joblib.dump(model, "phishing_model.pkl")

# Save vectorizer
joblib.dump(vectorizer, "vectorizer.pkl")

# Save graph image
plt.imshow(cm)

plt.title("Confusion Matrix")

plt.colorbar()

plt.savefig("confusion_matrix.png")

print("Training Complete")