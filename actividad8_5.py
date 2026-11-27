"""
Programación Orientada a Objetos 2026-2
Docente: Walter Hugo Arboleda Mazo
Actividad 5 - Ejercicio 8.5: Gestión de contenidos (Hotel)
Estudiante: Diana Esther Gonzalez Salgado

Hotel de 10 habitaciones:
  - Habitaciones 1 a 5: $120,000 por día.
  - Habitaciones 6 a 10: $160,000 por día.
Permite consultar el estado de las habitaciones (verde = disponible,
rojo = no disponible), registrar el ingreso de un huésped y registrar
su salida calculando los días y el total a pagar.
"""

import tkinter as tk
from dataclasses import dataclass
from datetime import date, datetime
from tkinter import messagebox, simpledialog, ttk
from typing import Optional

# --------------------------- Estilo de la interfaz ---------------------------
FAMILIA = "Helvetica"
COLOR_FONDO = "#F4F6FA"
COLOR_PRIMARIO = "#2F5D8A"
COLOR_PRIMARIO_OSCURO = "#244A70"
COLOR_TEXTO = "#1F2937"
COLOR_DISPONIBLE = "#C8F5C8"
COLOR_OCUPADA = "#F8C4C4"
NUM_HABITACIONES = 10
PRECIO_BAJO, PRECIO_ALTO = 120_000, 160_000   # habitaciones 1-5 y 6-10


def aplicar_estilo(raiz):
    """Configura un tema único (colores, fuentes y botones) para toda la app."""
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=COLOR_FONDO)
    estilo.configure(".", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=(FAMILIA, 10))
    estilo.configure("Titulo.TLabel", font=(FAMILIA, 14, "bold"), foreground=COLOR_PRIMARIO)
    estilo.configure("Resumen.TLabel", font=(FAMILIA, 11, "bold"), foreground=COLOR_PRIMARIO)
    estilo.configure("TButton", padding=(14, 6))
    estilo.configure("Primario.TButton", background=COLOR_PRIMARIO, foreground="white")
    estilo.map("Primario.TButton", background=[("active", COLOR_PRIMARIO_OSCURO)])


def centrar(ventana, padre):
    """Centra una ventana respecto a su ventana padre."""
    ventana.update_idletasks()
    x = padre.winfo_rootx() + (padre.winfo_width() - ventana.winfo_width()) // 2
    y = padre.winfo_rooty() + (padre.winfo_height() - ventana.winfo_height()) // 2
    ventana.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def formato_dinero(valor):
    return f"${valor:,.0f}"


def leer_fecha(texto):
    """Convierte 'AAAA-MM-DD' en date; lanza ValueError si el formato no es válido."""
    return datetime.strptime(texto.strip(), "%Y-%m-%d").date()


# ------------------------------ Clases del modelo ----------------------------
@dataclass
class Huesped:
    nombre: str
    apellidos: str
    documento: str

    def nombre_completo(self):
        return f"{self.nombre} {self.apellidos}"


@dataclass
class Habitacion:
    numero: int
    precio_dia: int
    huesped: Optional[Huesped] = None
    fecha_ingreso: Optional[date] = None

    def disponible(self):
        return self.huesped is None

    def ocupar(self, huesped, fecha):
        self.huesped, self.fecha_ingreso = huesped, fecha

    def liberar(self):
        self.huesped = self.fecha_ingreso = None

    def calcular_dias(self, fecha_salida):
        """Días de estadía; si entra y sale el mismo día se cobra un día."""
        return max(1, (fecha_salida - self.fecha_ingreso).days)

    def calcular_total(self, fecha_salida):
        return self.calcular_dias(fecha_salida) * self.precio_dia


class Hotel:
    def __init__(self):
        self.habitaciones = [
            Habitacion(n, PRECIO_BAJO if n <= 5 else PRECIO_ALTO)
            for n in range(1, NUM_HABITACIONES + 1)
        ]
        self._por_numero = {h.numero: h for h in self.habitaciones}   # búsqueda directa

    def buscar(self, numero):
        return self._por_numero.get(numero)


# ------------------------------- Ventanas (GUI) ------------------------------
class VentanaRegistro(tk.Toplevel):
    """Registro del ingreso de un huésped a una habitación disponible."""

    def __init__(self, padre, habitacion, al_registrar):
        super().__init__(padre)
        self.title(f"Registrar huésped - Habitación {habitacion.numero}")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)
        self.habitacion, self.al_registrar = habitacion, al_registrar

        self.var_fecha = tk.StringVar(value=date.today().isoformat())
        self.var_nombre = tk.StringVar()
        self.var_apellidos = tk.StringVar()
        self.var_documento = tk.StringVar()

        marco = ttk.Frame(self, padding=18)
        marco.pack()
        ttk.Label(marco, text=f"Habitación {habitacion.numero}", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        campos = (("Fecha de ingreso (AAAA-MM-DD):", self.var_fecha),
                  ("Nombre:", self.var_nombre),
                  ("Apellidos:", self.var_apellidos),
                  ("Documento de identidad:", self.var_documento))
        for fila, (etiqueta, variable) in enumerate(campos, start=1):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=5)
            ttk.Entry(marco, textvariable=variable, width=22).grid(row=fila, column=1, pady=5, padx=(12, 0))
        ttk.Button(marco, text="Registrar huésped", style="Primario.TButton",
                   command=self.registrar).grid(row=5, column=0, columnspan=2, pady=(14, 0))

        self.bind("<Return>", lambda _e: self.registrar())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.transient(padre)
        centrar(self, padre)
        self.grab_set()

    def registrar(self):
        nombre, apellidos = self.var_nombre.get().strip(), self.var_apellidos.get().strip()
        documento = self.var_documento.get().strip()
        if not (nombre and apellidos and documento):
            messagebox.showerror("Datos incompletos", "Debe completar todos los campos.", parent=self)
            return
        if not documento.isdigit():
            messagebox.showerror("Dato inválido", "El documento debe contener solo números.", parent=self)
            return
        try:
            fecha = leer_fecha(self.var_fecha.get())
        except ValueError:
            messagebox.showerror("Fecha inválida", "Use el formato AAAA-MM-DD (ej. 2026-11-22).", parent=self)
            return

        huesped = Huesped(nombre, apellidos, documento)
        self.habitacion.ocupar(huesped, fecha)
        messagebox.showinfo("Registro exitoso",
                            f"{huesped.nombre_completo()} ocupa la habitación {self.habitacion.numero}.",
                            parent=self)
        self.al_registrar()
        self.destroy()


class VentanaHabitaciones(tk.Toplevel):
    """Muestra las 10 habitaciones; al pulsar una disponible se registra el huésped."""

    def __init__(self, padre, hotel):
        super().__init__(padre)
        self.title("Habitaciones")
        self.configure(bg=COLOR_FONDO)
        self.hotel = hotel
        self.botones = {}

        marco = ttk.Frame(self, padding=14)
        marco.pack()
        ttk.Label(marco, text="Seleccione la habitación a ocupar", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=5, pady=(0, 10))
        for i, habitacion in enumerate(hotel.habitaciones):
            boton = tk.Button(marco, width=16, height=4, relief="flat", borderwidth=0,
                              font=(FAMILIA, 10), cursor="hand2",
                              command=lambda h=habitacion: self.seleccionar(h))
            boton.grid(row=1 + i // 5, column=i % 5, padx=5, pady=5)
            self.botones[habitacion.numero] = boton

        ttk.Button(marco, text="Cerrar", command=self.destroy).grid(
            row=3, column=0, columnspan=5, pady=(12, 0))
        self.bind("<Escape>", lambda _e: self.destroy())
        self.actualizar()
        centrar(self, padre)

    def actualizar(self):
        for h in self.hotel.habitaciones:
            color = COLOR_DISPONIBLE if h.disponible() else COLOR_OCUPADA
            estado = "Disponible" if h.disponible() else "No disponible"
            self.botones[h.numero].config(
                text=f"Habitación {h.numero}\n{formato_dinero(h.precio_dia)}/día\n{estado}",
                bg=color, activebackground=color)

    def seleccionar(self, habitacion):
        if habitacion.disponible():
            VentanaRegistro(self, habitacion, self.actualizar)
        else:
            messagebox.showinfo("Habitación no disponible",
                                f"La habitación {habitacion.numero} está ocupada por "
                                f"{habitacion.huesped.nombre_completo()}.", parent=self)


class VentanaSalida(tk.Toplevel):
    """Registro de la salida de un huésped: calcula días y total a pagar."""

    def __init__(self, padre, habitacion):
        super().__init__(padre)
        self.title(f"Salida - Habitación {habitacion.numero}")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)
        self.habitacion = habitacion
        self.var_salida = tk.StringVar(value=date.today().isoformat())
        self.var_resumen = tk.StringVar(value="Días: -   |   Total a pagar: -")

        marco = ttk.Frame(self, padding=18)
        marco.pack()
        ttk.Label(marco, text=f"Habitación {habitacion.numero}", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 10))
        datos = (("Huésped:", habitacion.huesped.nombre_completo()),
                 ("Fecha de ingreso:", habitacion.fecha_ingreso.isoformat()),
                 ("Precio por día:", formato_dinero(habitacion.precio_dia)))
        for fila, (etiqueta, valor) in enumerate(datos, start=1):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=3)
            ttk.Label(marco, text=valor).grid(row=fila, column=1, sticky="e", pady=3, padx=(24, 0))

        ttk.Label(marco, text="Fecha de salida (AAAA-MM-DD):").grid(row=4, column=0, sticky="w", pady=(8, 3))
        ttk.Entry(marco, textvariable=self.var_salida, width=14).grid(row=4, column=1, pady=(8, 3), padx=(24, 0))
        ttk.Label(marco, textvariable=self.var_resumen, style="Resumen.TLabel").grid(
            row=5, column=0, columnspan=2, pady=12)

        botones = ttk.Frame(marco)
        botones.grid(row=6, column=0, columnspan=2)
        ttk.Button(botones, text="Calcular total", command=self.calcular).pack(side=tk.LEFT, padx=5)
        ttk.Button(botones, text="Registrar salida", style="Primario.TButton",
                   command=self.registrar).pack(side=tk.LEFT, padx=5)

        self.bind("<Escape>", lambda _e: self.destroy())
        self.transient(padre)
        centrar(self, padre)
        self.grab_set()

    def validar_fecha(self):
        """Devuelve la fecha de salida válida o None (mostrando el error)."""
        try:
            fecha = leer_fecha(self.var_salida.get())
        except ValueError:
            messagebox.showerror("Fecha inválida", "Use el formato AAAA-MM-DD (ej. 2026-11-26).", parent=self)
            return None
        if fecha < self.habitacion.fecha_ingreso:
            messagebox.showerror("Fecha inválida",
                                 "La fecha de salida no puede ser anterior a la de ingreso.", parent=self)
            return None
        return fecha

    def calcular(self):
        fecha = self.validar_fecha()
        if fecha is None:
            return None
        total = self.habitacion.calcular_total(fecha)
        self.var_resumen.set(f"Días: {self.habitacion.calcular_dias(fecha)}   |   "
                             f"Total a pagar: {formato_dinero(total)}")
        return total

    def registrar(self):
        total = self.calcular()
        if total is None:
            return
        huesped = self.habitacion.huesped.nombre_completo()
        self.habitacion.liberar()
        messagebox.showinfo("Salida registrada",
                            f"{huesped} salió de la habitación {self.habitacion.numero}.\n"
                            f"Total pagado: {formato_dinero(total)}", parent=self)
        self.destroy()


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de hotel")
        self.geometry("380x270")
        self.resizable(False, False)
        aplicar_estilo(self)
        self.hotel = Hotel()

        banner = tk.Frame(self, bg=COLOR_PRIMARIO)
        banner.pack(fill=tk.X)
        tk.Label(banner, text="Sistema de hotel", bg=COLOR_PRIMARIO, fg="white",
                 font=(FAMILIA, 18, "bold")).pack(pady=18)

        for texto, comando, estilo in (("Consultar habitaciones", self.consultar, "Primario.TButton"),
                                       ("Salida de huéspedes", self.salida, "TButton"),
                                       ("Salir", self.destroy, "TButton")):
            ttk.Button(self, text=texto, style=estilo, width=26, command=comando).pack(pady=(14, 0) if texto.startswith("Consultar") else (8, 0))

    def consultar(self):
        VentanaHabitaciones(self, self.hotel)

    def salida(self):
        numero = simpledialog.askinteger("Salida de huéspedes", f"Número de habitación (1-{NUM_HABITACIONES}):",
                                         parent=self, minvalue=1, maxvalue=NUM_HABITACIONES)
        if numero is None:
            return
        habitacion = self.hotel.buscar(numero)
        if habitacion.disponible():
            messagebox.showinfo("Habitación disponible", f"La habitación {numero} no tiene huésped registrado.")
        else:
            VentanaSalida(self, habitacion)


if __name__ == "__main__":
    VentanaPrincipal().mainloop()
