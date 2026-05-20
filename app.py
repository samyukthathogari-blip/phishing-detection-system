from flask import Flask, render_template, request
import joblib
import re
import numpy as np
import pandas as pd

app = Flask(__name__)

# Load model
model = joblib.load("phishing_model.pkl")

# Load vectorizer
vectorizer = joblib.load("vectorizer.pkl")

# Feature extraction
def extract_features(email):

    features = {}

    features['url_count'] = len(
        re.findall(r'http[s]?://', email)
    )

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

@app.route("/", methods=["GET", "POST"])

def home():

    prediction = ""

    if request.method == "POST":

        email = request.form["email"]

        # Convert text
        text_features = vectorizer.transform([email])

        # Extract custom features
        custom_features = pd.DataFrame([
            extract_features(email)
        ])

        # Combine features
        final_features = np.hstack((
            text_features.toarray(),
            custom_features.values
        ))

        # Prediction
        result = model.predict(final_features)

        if result[0] == 1:
            prediction = "⚠️ PHISHING EMAIL DETECTED"
        else:
            prediction = "✅ SAFE EMAIL"

    return render_template(
        "index.html",
        prediction=prediction
    )

if __name__ == "__main__":
    app.run(debug=True)