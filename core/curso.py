class Curso:
    def __init__(self, nombre):
        self.nombre = nombre
        self.estudiantes = []

    def agregar_estudiante(self, nombre, identidad, codigo, edad):
        estudiante = {
            "nombre": nombre,
            "identidad": identidad,
            "codigo": codigo,
            "edad": edad
        }
        self.estudiantes.append(estudiante)
        return True

    def eliminar_estudiante(self, identidad):
        # Elimina por cédula / número de identidad
        for est in self.estudiantes:
            if est["identidad"] == identidad:
                self.estudiantes.remove(est)
                return True
        return False

    def total(self):
        return len(self.estudiantes)

    def listar(self):
        return self.estudiantes
