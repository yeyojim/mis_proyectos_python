#!/usr/bin/env python3
"""
Script para entrenar el clasificador desde data/estudiantes.json

Uso:
    python3 scripts/train_classifier.py

El script carga estudiantes de data/estudiantes.json, busca la columna 'aprobado',
y entrena un RandomForestClassifier si existen datos etiquetados.
El modelo se guarda en models/classifier.joblib.

Si no existe la columna 'aprobado', se informa y no se entrena.
"""

import sys
import os
import json

# Añadir el directorio raíz al path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import ai_classifier as ai


def main():
    db_path = "data/estudiantes.json"
    
    # Cargar estudiantes
    if not os.path.exists(db_path):
        print(f"Error: {db_path} no existe")
        return 1
    
    try:
        with open(db_path, "r") as f:
            estudiantes = json.load(f)
    except Exception as e:
        print(f"Error cargando {db_path}: {e}")
        return 1
    
    if not estudiantes:
        print(f"Advertencia: {db_path} está vacío. Nada que entrenar.")
        return 0
    
    print(f"Leyendo {len(estudiantes)} estudiantes desde {db_path}...")
    
    # Entrenar
    model, acc = ai.train_from_list(estudiantes)
    
    if model is None:
        print("\nNo se encontró columna 'aprobado' en los datos.")
        print("Para entrenar supervisado, asegúrate de que cada estudiante tenga el campo 'aprobado' (0 o 1).")
        print("\nEjemplo de estructura:")
        print(json.dumps({
            "nombre": "Juan Pérez",
            "identidad": "0801-1990-00001",
            "codigo": "1001",
            "edad": 20,
            "aprobado": 1
        }, indent=2))
        return 0
    
    print(f"\nModelo entrenado exitosamente!")
    print(f"Precisión en conjunto de test: {acc:.2%}")
    print(f"Modelo guardado en: models/classifier.joblib")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
