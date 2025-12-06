# Gestión de Curso con Clasificador IA (scikit-learn)

Sistema de gestión de estudiantes con capacidad de clasificación supervisada usando un modelo Random Forest.

## 🚀 Inicio Rápido

### 1. Instalar dependencias

```bash
python3 -m pip install -r requirements.txt
```

### 2. Ejecutar la interfaz gráfica (Tkinter)

```bash
python3 ui/main.py
```

La interfaz permite:
- **Agregar, eliminar y listar** estudiantes
- **Entrenar un clasificador** (si hay etiqueta `aprobado`)
- **Predecir** si un estudiante aprobará o reprobará

---

## 📊 Uso del Clasificador

### Opción A: Interfaz Gráfica (Tkinter)

1. Abre `ui/main.py`:
   ```bash
   python3 ui/main.py
   ```

2. Agrega estudiantes con:
   - Nombre
   - Número de identidad
   - Código del estudiante
   - Edad

3. **Entrenar modelo:**
   - Primero, añade la columna `aprobado` (0 o 1) a cada estudiante en `data/estudiantes.json`
   - Haz clic en **"Entrenar Clasificador"**
   - Se guardará el modelo en `models/classifier.joblib`

4. **Hacer predicciones:**
   - Selecciona un estudiante de la lista
   - Haz clic en **"Predecir Seleccionado"**
   - Verás la predicción y una explicación

### Opción B: Línea de Comandos (Scripts)

#### Entrenar desde CLI

```bash
python3 scripts/train_classifier.py
```

**Requisito:** tu `data/estudiantes.json` debe tener la columna `aprobado` con valores 0 o 1.

**Ejemplo de estructura:**
```json
[
  {
    "nombre": "Juan Pérez",
    "identidad": "0801-1990-00001",
    "codigo": "1001",
    "edad": 20,
    "aprobado": 1
  },
  {
    "nombre": "María García",
    "identidad": "0801-1990-00002",
    "codigo": "1002",
    "edad": 19,
    "aprobado": 1
  },
  {
    "nombre": "Pedro López",
    "identidad": "0801-1990-00003",
    "codigo": "1003",
    "edad": 17,
    "aprobado": 0
  }
]
```

**Output esperado:**
```
Leyendo 3 estudiantes desde data/estudiantes.json...

Modelo entrenado exitosamente!
Precisión en conjunto de test: 100.00%
Modelo guardado en: models/classifier.joblib
```

#### Predecir desde CLI

Hay tres formas de hacer predicciones:

**Por identidad:**
```bash
python3 scripts/predict.py --identidad 0801-1990-00001
```

**Por índice (posición en lista, 0-indexed):**
```bash
python3 scripts/predict.py --index 0
```

**Por nombre parcial:**
```bash
python3 scripts/predict.py --nombre Juan
```

**Output esperado:**
```
============================================================
Estudiante: Juan Pérez
Identidad: 0801-1990-00001
Código: 1001
Edad: 20
------------------------------------------------------------
Predicción: APROBADO
Explicación: Modelo cargado: pred=1 (edad=20, codigo_num=1001)
============================================================
```

---

## 📁 Estructura del Proyecto

```
.
├── core/
│   ├── ai_classifier.py      # Módulo del clasificador (train, predict, load/save)
│   ├── curso.py              # Clase Curso (gestión de estudiantes)
│   └── __init__.py
├── data/
│   ├── database.py           # Funciones para cargar/guardar JSON
│   ├── estudiantes.json      # Base de datos de estudiantes
│   └── __init__.py
├── ui/
│   ├── main.py               # Interfaz Tkinter con botones para entrenar/predecir
│   └── __init__.py
├── scripts/
│   ├── train_classifier.py   # Script para entrenar desde CLI
│   ├── predict.py            # Script para predecir desde CLI
│   └── __init__.py (opcional)
├── models/                   # Directorio (se crea automáticamente)
│   └── classifier.joblib     # Modelo guardado (se crea después de entrenar)
├── requirements.txt          # Dependencias Python
└── README.md                 # Este archivo
```

---

## 🔧 Características del Modelo

- **Algoritmo:** Random Forest Classifier (100 árboles)
- **Features utilizadas:**
  - `edad`: edad del estudiante
  - `codigo`: código del estudiante (convertido a número)
- **Target:** `aprobado` (0 = reprobado, 1 = aprobado)
- **Split:** 80% entrenamiento, 20% test
- **Serialización:** joblib (archivo `models/classifier.joblib`)

---

## ⚠️ Notas Importantes

### Sin etiquetas (`aprobado`):
Si tus estudiantes **no tienen la columna `aprobado`**, el modelo:
- **No se entrenará** con datos supervisados
- Usará una **regla simple**: edad >= 18 → aprobado, si no → reprobado
- Puedes seguir usando la predicción, pero sin la precisión de un modelo entrenado

### Agregar etiquetas:
Para mejor precisión, añade manualmente o mediante algún script el campo `aprobado` a cada estudiante en `data/estudiantes.json`:

```python
# Ejemplo: asignar etiqueta automática (solo para demo)
import json
with open("data/estudiantes.json", "r") as f:
    estudiantes = json.load(f)

for est in estudiantes:
    # Ejemplo: aprobado si edad >= 18
    est["aprobado"] = 1 if est.get("edad", 0) >= 18 else 0

with open("data/estudiantes.json", "w") as f:
    json.dump(estudiantes, f, indent=4)
```

---

## 🛠️ Tecnologías Usadas

- **Python 3.x**
- **pandas:** manipulación de datos
- **scikit-learn:** entrenamiento del modelo
- **joblib:** serialización del modelo
- **tkinter:** interfaz gráfica (incluida en Python)

---

## 📝 Ejemplos de Uso Completo

### Ejemplo 1: Entrenar y Predecir (Interfaz Gráfica)

```bash
# 1. Instalar dependencias
python3 -m pip install -r requirements.txt

# 2. Abrir interfaz gráfica
python3 ui/main.py

# 3. En la interfaz:
#    - Agrega estudiantes
#    - Edita data/estudiantes.json y añade "aprobado" (0 o 1) a cada uno
#    - Pulsa "Entrenar Clasificador"
#    - Selecciona un estudiante y pulsa "Predecir Seleccionado"
```

### Ejemplo 2: Entrenar desde CLI

```bash
# Asumiendo que data/estudiantes.json tiene datos con "aprobado"
python3 scripts/train_classifier.py

# Output:
# Leyendo 10 estudiantes desde data/estudiantes.json...
# Modelo entrenado exitosamente!
# Precisión en conjunto de test: 85.00%
# Modelo guardado en: models/classifier.joblib
```

### Ejemplo 3: Predecir desde CLI

```bash
# Predecir para el primer estudiante
python3 scripts/predict.py --index 0

# Predecir por identidad
python3 scripts/predict.py --identidad 0801-1990-00001

# Predecir por nombre parcial
python3 scripts/predict.py --nombre Juan
```

---

## 🔄 Rollback / Desactivar IA

Si quieres **desactivar el clasificador** temporalmente:

1. **En la interfaz gráfica (`ui/main.py`):**
   - Simplemente **no hagas clic** en "Entrenar Clasificador" ni en "Predecir Seleccionado"
   - El resto de la funcionalidad (agregar, eliminar, listar) sigue funcionando

2. **Eliminar el modelo guardado:**
   ```bash
   rm -f models/classifier.joblib
   ```
   Luego, los comandos CLI usarán la regla simple (edad >= 18)

3. **Desinstalar dependencias (si no las necesitas):**
   ```bash
   python3 -m pip uninstall pandas scikit-learn joblib -y
   ```

---

## 📞 Soporte

Si tienes problemas:

1. **Error de importación (`ModuleNotFoundError`):** ejecuta `python3 -m pip install -r requirements.txt`
2. **Archivo `estudiantes.json` no existe:** ejecuta `ui/main.py` una vez para crear la estructura
3. **Modelo no entrena:** verifica que tus datos en `data/estudiantes.json` tengan la columna `aprobado` con valores 0 o 1
4. **Predicción lenta:** si el conjunto de datos es muy grande, considera reducir `n_estimators` en `core/ai_classifier.py`

---

## 📄 Licencia

Este proyecto es de código abierto. Úsalo libremente.

---

**Última actualización:** 5 de diciembre de 2025
