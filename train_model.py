import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
df = pd.read_csv("training_data.csv")
print("Loaded", len(df), "rows")
X = df["text"].values
y = df["label"].values
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
pipeline = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1,2), max_features=5000, stop_words="english", sublinear_tf=True)), ("clf", LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs"))])
pipeline.fit(X_train, y_train)
y_pred = pipeline.predict(X_test)
print("Accuracy:", round(accuracy_score(y_test, y_pred)*100, 2))
print(classification_report(y_test, y_pred))
joblib.dump(pipeline, "carbon_nlp_model.pkl")
print("Done!")
