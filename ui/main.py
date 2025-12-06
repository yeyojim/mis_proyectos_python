
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import messagebox, Toplevel

from core.curso import Curso
from data.database import cargar_estudiantes, guardar_estudiantes, restaurar_desde_backup
from core import ai_classifier as ai

curso = Curso("Python Básico")
curso.estudiantes = cargar_estudiantes()


def agregar():
    nombre = entry_nombre.get().strip()
    identidad = entry_identidad.get().strip()
    codigo = entry_codigo.get().strip()
    edad = entry_edad.get().strip()
    aprobado_str = combo_aprobado.get().strip()

    if not (nombre and identidad and codigo and edad and aprobado_str):
        messagebox.showwarning("Error", "Todos los campos son obligatorios")
        return

    if not edad.isdigit():
        messagebox.showwarning("Error", "La edad debe ser un número")
        return

    try:
        aprobado = 1 if aprobado_str == "Aprobado" else 0
    except Exception:
        messagebox.showwarning("Error", "Selecciona Aprobado o Reprobado")
        return

    ok = curso.agregar_estudiante(nombre, identidad, codigo, int(edad))

    if ok:
        # Actualizar el estudiante con el campo aprobado
        for est in curso.estudiantes:
            if est["identidad"] == identidad:
                est["aprobado"] = aprobado
                break
        saved = guardar_estudiantes(curso.listar())
        if not saved:
            # revertir: eliminar el estudiante agregado
            curso.eliminar_estudiante(identidad)
            actualizar_lista()
            actualizar_total()
            messagebox.showerror("Error", "No se pudo guardar el estudiante en disco. Comprueba permisos y espacio.")
            return
        actualizar_lista()
        actualizar_total()
        limpiar_campos()
        messagebox.showinfo("OK", "Estudiante agregado")
    else:
        messagebox.showwarning("Error", "El estudiante ya existe (identidad o código repetido)")


def eliminar():
    identidad = entry_identidad.get().strip()

    if not identidad:
        messagebox.showwarning("Error", "Debe ingresar número de identidad")
        return

    # Buscar y guardar copia antes de eliminar
    estudiante_copia = None
    for est in curso.listar():
        if est.get("identidad") == identidad:
            estudiante_copia = est.copy()
            break

    ok = curso.eliminar_estudiante(identidad)

    if ok:
        # Intentar guardar cambios; si falla, intentar restaurar la copia
        saved = guardar_estudiantes(curso.listar())
        if not saved:
            # Restaurar desde la copia si existe
            if estudiante_copia:
                restored_ok = curso.agregar_estudiante(
                    estudiante_copia.get("nombre"),
                    estudiante_copia.get("identidad"),
                    estudiante_copia.get("codigo"),
                    estudiante_copia.get("edad")
                )
                if restored_ok:
                    # Restaurar campo 'aprobado' si existía
                    for est in curso.estudiantes:
                        if est.get("identidad") == estudiante_copia.get("identidad"):
                            if "aprobado" in estudiante_copia:
                                est["aprobado"] = estudiante_copia.get("aprobado")
                            break
                    # Intentar guardar nuevamente
                    guard2 = guardar_estudiantes(curso.listar())
                    if guard2:
                        messagebox.showerror("Error", "No se pudo actualizar el archivo en disco después de eliminar. Se restauró localmente el estudiante y se guardó correctamente.")
                    else:
                        messagebox.showerror("Error", "No se pudo guardar los cambios en disco. La restauración local también falló — revisa permisos/espacio.")
                else:
                    messagebox.showerror("Error", "No se pudo guardar los cambios en disco y la restauración del estudiante falló (identidad duplicada?).")
            else:
                messagebox.showerror("Error", "No se pudo guardar los cambios en disco. No se encontró copia para restaurar.")
            # Actualizar vista (aunque la persistencia haya fallado)
            actualizar_lista()
            actualizar_total()
            limpiar_campos()
            return

        actualizar_lista()
        actualizar_total()
        limpiar_campos()
        messagebox.showinfo("OK", "Estudiante eliminado")
    else:
        messagebox.showwarning("Error", "No existe un estudiante con esa identidad")


def actualizar_lista():
    lista.delete(0, tk.END)
    for est in curso.listar():
        estado = "✓ Apr" if est.get('aprobado') == 1 else "✗ Rep"
        lista.insert(tk.END, f"{est['nombre']} - ID:{est['identidad']} - Código:{est['codigo']} - Edad:{est['edad']} - {estado}")


def actualizar_total():
    total_label.config(text=f"Total estudiantes: {curso.total()}")


def mostrar_lista_en_ventana():
    ventana = Toplevel(root)
    ventana.title("Lista Completa")
    ventana.geometry("400x500")

    texto = tk.Text(ventana, width=50, height=30)
    texto.pack()

    for est in curso.listar():
        estado = "Aprobado" if est.get('aprobado') == 1 else "Reprobado"
        texto.insert(
            tk.END,
            f"Nombre: {est['nombre']}\n"
            f"Identidad: {est['identidad']}\n"
            f"Código: {est['codigo']}\n"
            f"Edad: {est['edad']}\n"
            f"Estado: {estado}\n"
            "-----------------------------\n"
        )


def limpiar_campos():
    entry_nombre.delete(0, tk.END)
    entry_identidad.delete(0, tk.END)
    entry_codigo.delete(0, tk.END)
    entry_edad.delete(0, tk.END)
    combo_aprobado.set("")


# ------------------------
# Interfaz gráfica Tkinter
# ------------------------
root = tk.Tk()
root.title("Gestión de Curso")
root.geometry("500x600")

tk.Label(root, text="Nombre:").pack()
entry_nombre = tk.Entry(root)
entry_nombre.pack()

tk.Label(root, text="Número de Identidad:").pack()
entry_identidad = tk.Entry(root)
entry_identidad.pack()

tk.Label(root, text="Código del Estudiante:").pack()
entry_codigo = tk.Entry(root)
entry_codigo.pack()

tk.Label(root, text="Edad:").pack()
entry_edad = tk.Entry(root)
entry_edad.pack()

tk.Label(root, text="Estado:").pack()
combo_aprobado = tk.StringVar()
combo_aprobado_widget = tk.OptionMenu(root, combo_aprobado, "Aprobado", "Reprobado")
combo_aprobado_widget.pack()

tk.Button(root, text="Agregar", width=20, command=agregar).pack(pady=5)
tk.Button(root, text="Eliminar", width=20, command=eliminar).pack(pady=5)
tk.Button(root, text="Listar Detallado", width=20, command=mostrar_lista_en_ventana).pack(pady=5)

# Función para recuperar desde backup
def recuperar_backup():
    ok = restaurar_desde_backup()
    if ok:
        # Recargar datos
        curso.estudiantes = cargar_estudiantes()
        actualizar_lista()
        actualizar_total()
        messagebox.showinfo("Recuperación", "Base de datos restaurada desde backup exitosamente.")
    else:
        messagebox.showwarning("Recuperación", "No hay archivo de backup disponible o no se pudo restaurar.")

tk.Button(root, text="Recuperar desde Backup", width=20, command=recuperar_backup).pack(pady=5)

# Botón para entrenar y predecir
def entrenar_clasificador():
    estudiantes = curso.listar()
    model, acc = ai.train_from_list(estudiantes)
    if model is None:
        messagebox.showinfo("Entrenamiento", "No se encontró columna 'aprobado' en los datos. Ningún modelo supervisado fue entrenado. Las predicciones usarán una regla simple (edad >= 18).\n\nPara entrenar un modelo supervisado añade el campo 'aprobado' (0 o 1) a cada estudiante en `data/estudiantes.json`.")
        return

    messagebox.showinfo("Entrenamiento", f"Modelo entrenado y guardado en 'models/classifier.joblib'\nPrecisión en test: {acc:.2f}")


def predecir_seleccionado():
    sel = lista.curselection()
    if not sel:
        messagebox.showwarning("Predicción", "Seleccione un estudiante de la lista primero")
        return

    idx = sel[0]
    estudiantes = curso.listar()
    estudiante = estudiantes[idx]
    pred, explanation = ai.predict_for_student(estudiante)
    estado = 'aprobado' if pred == 1 else 'reprobado'
    messagebox.showinfo("Predicción", f"Predicción: {estado}\n\n{explanation}")

tk.Button(root, text="Entrenar Clasificador", width=20, command=entrenar_clasificador).pack(pady=5)
tk.Button(root, text="Predecir Seleccionado", width=20, command=predecir_seleccionado).pack(pady=5)

lista = tk.Listbox(root, width=60, height=12)
lista.pack(pady=10)

total_label = tk.Label(root, text=f"Total estudiantes: {curso.total()}", font=("Arial", 12))
total_label.pack(pady=10)

actualizar_lista()

root.mainloop()
