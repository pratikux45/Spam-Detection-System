"""
One-time setup helper for the spam detection backend.

Usage (Windows):
    python setup.py

This will:
- Download required NLTK corpora (punkt, stopwords, wordnet, omw-1.4)
- Ensure model and vectorizer files exist by running train_model.py if missing
- Create an empty SQLite DB if needed
"""
import subprocess
import sys
import os
import nltk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")
DB_PATH = os.path.join(BASE_DIR, "spam_history.db")

REQUIRED_NLTK = ["punkt", "stopwords", "wordnet", "omw-1.4"]


def install_nltk_data():
    print("[*] Ensuring NLTK data packages...")
    for pkg in REQUIRED_NLTK:
        try:
            nltk.data.find(f"tokenizers/{pkg}")
        except LookupError:
            try:
                nltk.data.find(f"corpora/{pkg}")
            except LookupError:
                print(f" - Downloading NLTK package: {pkg}")
                nltk.download(pkg)


def ensure_model():
    if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
        print("[OK] Model and vectorizer already present.")
        return

    print("[*] Model or vectorizer missing — running training pipeline (this may take a while)...")
    rc = subprocess.call([sys.executable, os.path.join(BASE_DIR, "train_model.py")])
    if rc != 0:
        print("[ERROR] Training script failed. Check output above.")
    else:
        print("[OK] Training completed — model and vectorizer should be created.")


def ensure_db():
    if not os.path.exists(DB_PATH):
        print("[*] Creating empty SQLite DB file...")
        open(DB_PATH, "a").close()
        print("[OK] Database file created.")
    else:
        print("[OK] Database file exists.")


if __name__ == "__main__":
    install_nltk_data()
    ensure_model()
    ensure_db()
    print("\nSetup complete. You can now run: python app.py")
