import os
from typing import List, Dict, Tuple, Optional

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib


MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "classifier.joblib")


def _ensure_model_dir():
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR, exist_ok=True)


class RuleBasedClassifier:
    """Fallback simple classifier implemented as a rule on age.

    Predicts 1 if edad >= 18 else 0. Used when no labeled data is available.
    """
    def predict(self, X):
        # X: DataFrame or list-like with column 'edad'
        if hasattr(X, "get") or isinstance(X, dict):
            edad = X.get("edad", 0)
            return [1 if edad >= 18 else 0]
        try:
            edads = [int(r) for r in X["edad"]]
        except Exception:
            # try to handle lists of dicts
            edads = [int(row.get("edad", 0)) for row in X]
        return [1 if e >= 18 else 0 for e in edads]


def train_from_list(estudiantes: List[Dict]) -> Tuple[Optional[RandomForestClassifier], float]:
    """Entrena un modelo supervisado a partir de una lista de diccionarios.

    Se espera que cada dict tenga al menos 'edad' y la columna objetivo 'aprobado' (0 o 1).
    Devuelve (modelo, accuracy). Si no hay columna objetivo, devuelve (None, 0.0).
    """
    if not estudiantes:
        return None, 0.0

    df = pd.DataFrame(estudiantes)

    if "aprobado" not in df.columns:
        # No hay etiquetas; no se puede entrenar supervisado
        return None, 0.0

    # Seleccionamos columnas numéricas simples como características
    features = []
    if "edad" in df.columns:
        features.append("edad")
    if "codigo" in df.columns:
        # intentar convertir código a entero cuando sea posible
        try:
            df["codigo_num"] = pd.to_numeric(df["codigo"], errors="coerce").fillna(0).astype(int)
            features.append("codigo_num")
        except Exception:
            pass

    if not features:
        return None, 0.0

    X = df[features].fillna(0)
    y = df["aprobado"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

    clf = RandomForestClassifier(n_estimators=100, random_state=0)
    clf.fit(X_train, y_train)

    preds = clf.predict(X_test)
    acc = float(accuracy_score(y_test, preds))

    _ensure_model_dir()
    joblib.dump(clf, MODEL_PATH)

    return clf, acc


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


def save_model(model):
    _ensure_model_dir()
    joblib.dump(model, MODEL_PATH)


def predict_for_student(estudiante: Dict) -> Tuple[int, str]:
    """Predice la etiqueta (0/1) para un estudiante dado.

    Retorna (label, explanation).
    Si existe un modelo entrenado, se usa; si no, se cae a la regla por edad.
    """
    model = load_model()
    if model is None:
        # usar regla simple
        rule = RuleBasedClassifier()
        pred = rule.predict([estudiante])[0]
        explanation = f"Regla: edad={estudiante.get('edad')} -> {'aprobado' if pred==1 else 'reprobado'}"
        return int(pred), explanation

    # construir vector de características similar al train
    try:
        edad = int(estudiante.get("edad", 0))
    except Exception:
        edad = 0
    try:
        codigo_num = int(estudiante.get("codigo", 0))
    except Exception:
        codigo_num = 0

    X = [[edad, codigo_num]]
    pred = int(model.predict(X)[0])
    explanation = f"Modelo cargado: pred={pred} (edad={edad}, codigo_num={codigo_num})"
    return pred, explanation
