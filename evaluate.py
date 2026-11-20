import json
from pathlib import Path
import joblib
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

data = json.loads(Path("intents.json").read_text(encoding="utf-8"))
items = data["intents"] if isinstance(data, dict) else data

texts, labels = [], []
for item in items:
    tag = item["label"]
    for phrase in item["phrases"]:
        texts.append(phrase.strip().lower())
        labels.append(tag)

_, X_test, _, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

model_path = Path("models/intent_classifier.joblib")
model = joblib.load(model_path)
y_pred = model.predict(X_test)

print(f"Model Source : {model_path}")
print(f"Test Samples : {len(X_test)}")
print(f"Accuracy     : {accuracy_score(y_test, y_pred):.4f}")
print(f"Macro F1     : {f1_score(y_test, y_pred, average='macro', zero_division=0):.4f}")
print(f"Weighted F1  : {f1_score(y_test, y_pred, average='weighted', zero_division=0):.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))