#!/usr/bin/env python3
"""
Script para predecir la etiqueta de un estudiante

Uso:
    python3 scripts/predict.py --identidad <ID>
    python3 scripts/predict.py --index <N>
    python3 scripts/predict.py --nombre <nombre_parcial>

Ejemplos:
    python3 scripts/predict.py --identidad 0801-1990-00001
    python3 scripts/predict.py --index 0
    python3 scripts/predict.py --nombre Juan

El script carga el estudiante de data/estudiantes.json y predice su etiqueta
usando el modelo guardado en models/classifier.joblib (si existe).
Si no existe modelo, usa una regla simple (edad >= 18).
"""

import sys
import os
import json
import argparse

# Añadir el directorio raíz al path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import ai_classifier as ai


def load_estudiantes():
    db_path = "data/estudiantes.json"
    if not os.path.exists(db_path):
        print(f"Error: {db_path} no existe", file=sys.stderr)
        sys.exit(1)
    
    try:
        with open(db_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error cargando {db_path}: {e}", file=sys.stderr)
        sys.exit(1)


def find_student(estudiantes, identidad=None, index=None, nombre=None):
    """Encuentra un estudiante por identidad, índice o nombre (parcial)."""
    if index is not None:
        if 0 <= index < len(estudiantes):
            return estudiantes[index]
        print(f"Error: índice {index} fuera de rango (hay {len(estudiantes)} estudiantes)", file=sys.stderr)
        return None
    
    if identidad:
        for est in estudiantes:
            if est.get("identidad") == identidad:
                return est
        print(f"Error: no se encontró estudiante con identidad '{identidad}'", file=sys.stderr)
        return None
    
    if nombre:
        matches = [est for est in estudiantes if nombre.lower() in est.get("nombre", "").lower()]
        if not matches:
            print(f"Error: no se encontró estudiante con nombre parcial '{nombre}'", file=sys.stderr)
            return None
        if len(matches) > 1:
            print(f"Advertencia: {len(matches)} estudiantes coinciden con '{nombre}':")
            for i, est in enumerate(matches):
                print(f"  [{i}] {est.get('nombre')} (ID: {est.get('identidad')})")
            print(f"Usando el primero: {matches[0].get('nombre')}", file=sys.stderr)
        return matches[0]
    
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Predecir la etiqueta de un estudiante",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Ejemplos:
  python3 scripts/predict.py --identidad 0801-1990-00001
  python3 scripts/predict.py --index 0
  python3 scripts/predict.py --nombre Juan
        """
    )
    parser.add_argument("--identidad", help="Número de identidad del estudiante")
    parser.add_argument("--index", type=int, help="Índice del estudiante en la lista (0-based)")
    parser.add_argument("--nombre", help="Nombre parcial del estudiante")
    
    args = parser.parse_args()
    
    if not (args.identidad or args.index is not None or args.nombre):
        parser.print_help()
        return 1
    
    # Cargar estudiantes
    estudiantes = load_estudiantes()
    
    # Encontrar el estudiante
    est = find_student(estudiantes, identidad=args.identidad, index=args.index, nombre=args.nombre)
    if est is None:
        return 1
    
    # Predecir
    pred, explanation = ai.predict_for_student(est)
    estado = "APROBADO" if pred == 1 else "REPROBADO"
    
    # Imprimir resultado
    print("\n" + "="*60)
    print(f"Estudiante: {est.get('nombre')}")
    print(f"Identidad: {est.get('identidad')}")
    print(f"Código: {est.get('codigo')}")
    print(f"Edad: {est.get('edad')}")
    print("-"*60)
    print(f"Predicción: {estado}")
    print(f"Explicación: {explanation}")
    print("="*60 + "\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
