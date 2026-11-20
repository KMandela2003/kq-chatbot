import json
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

raw_data = json.loads(Path("intents.json").read_text(encoding="utf-8"))
items = raw_data["intents"]

texts, labels = [], []
for item in items:
    tag = item["label"]
    for phrase in item["phrases"]:
        texts.append(phrase.strip().lower())
        labels.append(tag)

X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

features = FeatureUnion([
    ("word_tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, lowercase=True)),
    ("char_tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, lowercase=True)),
])

candidates = {
    "LogReg (C=2.0)": Pipeline([
        ("features", features),
        ("clf", LogisticRegression(C=2.0, max_iter=2000)),
    ]),
    "LogReg (C=5.0)": Pipeline([
        ("features", features),
        ("clf", LogisticRegression(C=5.0, max_iter=2000)),
    ]),
    "LinearSVC (C=1.0)": Pipeline([
        ("features", features),
        ("clf", LinearSVC(C=1.0)),
    ]),
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
best_name, best_score, best_model = None, -1.0, None

print(f"Total samples: {len(texts)} | Train (80%): {len(X_train)} | Held-out Test (20%): {len(X_test)}")
for name, pipe in candidates.items():
    scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro")
    print(f"{name:20s} -> 5-Fold Macro F1: {scores.mean():.4f} (+/- {scores.std():.4f})")
    if scores.mean() > best_score:
        best_name, best_score, best_model = name, scores.mean(), pipe

best_model.fit(X_train, y_train)
Path("models").mkdir(exist_ok=True)
artifact_path = Path("models/intent_classifier.joblib")
joblib.dump(best_model, artifact_path)
print(f"Selected best model: {best_name} | Saved artifact to: {artifact_path}")