"""
Programación Orientada a Objetos 2026-2
Docente: Walter Hugo Arboleda Mazo
Actividad 5 - Ejercicio 8.4: Cuadros de diálogo (Nómina)
Estudiante: Diana Esther Gonzalez Salgado

Aplicación con barra de menús (y botones de acceso rápido) que permite:
  - Agregar empleados mediante un cuadro de diálogo.
  - Calcular la nómina y mostrarla en una tabla con el total.
  - Guardar la nómina en "Nómina.txt" dentro de la carpeta elegida.
"""

import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

# --------------------------- Estilo de la interfaz ---------------------------
FAMILIA = "Helvetica"
COLOR_FONDO = "#F4F6FA"
COLOR_PRIMARIO = "#2F5D8A"
COLOR_PRIMARIO_OSCURO = "#244A70"
COLOR_TEXTO = "#1F2937"
COLOR_FILA_ALTERNA = "#E8EEF6"


def aplicar_estilo(raiz):
    """Configura un tema único (colores, fuentes y botones) para toda la app."""
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=COLOR_FONDO)
    estilo.configure(".", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=(FAMILIA, 10))
    estilo.configure("Titulo.TLabel", font=(FAMILIA, 12, "bold"), foreground=COLOR_PRIMARIO)
    estilo.configure("Total.TLabel", font=(FAMILIA, 12, "bold"), foreground=COLOR_PRIMARIO)
    estilo.configure("TButton", padding=(14, 6))
    estilo.configure("Primario.TButton", background=COLOR_PRIMARIO, foreground="white")
    estilo.map("Primario.TButton", background=[("active", COLOR_PRIMARIO_OSCURO)])
    estilo.configure("Treeview", rowheight=26, fieldbackground="white")
    estilo.configure("Treeview.Heading", background=COLOR_PRIMARIO, foreground="white",
                     font=(FAMILIA, 10, "bold"), padding=6)
    estilo.map("Treeview.Heading", background=[("active", COLOR_PRIMARIO_OSCURO)])


def centrar(ventana, padre):
    """Centra una ventana respecto a su ventana padre."""
    ventana.update_idletasks()
    x = padre.winfo_rootx() + (padre.winfo_width() - ventana.winfo_width()) // 2
    y = padre.winfo_rooty() + (padre.winfo_height() - ventana.winfo_height()) // 2
    ventana.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def formato_dinero(valor):
    """Devuelve un número como dinero: $1,234,567.00"""
    return f"${valor:,.2f}"


def leer_numero(texto, etiqueta):
    """Convierte texto a número no negativo; lanza ValueError con un mensaje claro."""
    try:
        valor = float(texto.replace(",", "").strip())
    except ValueError:
        raise ValueError(f"El campo '{etiqueta}' debe ser un número.") from None
    if valor < 0:
        raise ValueError(f"El campo '{etiqueta}' no puede ser negativo.")
    return valor


# ------------------------------ Clases del modelo ----------------------------
@dataclass
class Empleado:
    nombre: str
    apellidos: str
    cargo: str
    genero: str
    salario_dia: float
    dias_trabajados: int
    otros_ingresos: float
    pago_salud: float
    aporte_pension: float

    def calcular_salario_mensual(self):
        devengado = self.salario_dia * self.dias_trabajados + self.otros_ingresos
        return devengado - self.pago_salud - self.aporte_pension


class Nomina:
    def __init__(self):
        self.empleados = []

    def agregar_empleado(self, empleado):
        self.empleados.append(empleado)

    def calcular_total(self):
        return sum(e.calcular_salario_mensual() for e in self.empleados)

    def guardar_archivo(self, carpeta):
        """Escribe Nómina.txt en la carpeta indicada y devuelve la ruta."""
        ruta = Path(carpeta) / "Nómina.txt"
        lineas = ["NÓMINA DE EMPLEADOS", "=" * 70]
        lineas += [
            f"{e.nombre} {e.apellidos} | {e.cargo} | {e.genero} | "
            f"Sueldo mensual: {formato_dinero(e.calcular_salario_mensual())}"
            for e in self.empleados
        ]
        lineas += ["=" * 70, f"Total de la nómina: {formato_dinero(self.calcular_total())}"]
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        return str(ruta)


# ------------------------------- Ventanas (GUI) ------------------------------
class VentanaAgregarEmpleado(tk.Toplevel):
    CARGOS = ("Directivo", "Estratégico", "Operativo")

    def __init__(self, padre, nomina):
        super().__init__(padre)
        self.title("Agregar empleado")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)
        self.nomina = nomina

        self.var_nombre = tk.StringVar()
        self.var_apellidos = tk.StringVar()
        self.var_genero = tk.StringVar(value="Masculino")
        self.var_salario_dia = tk.StringVar()
        self.var_dias = tk.StringVar(value="30")
        self.var_otros = tk.StringVar(value="0")
        self.var_salud = tk.StringVar(value="0")
        self.var_pension = tk.StringVar(value="0")

        marco = ttk.Frame(self, padding=18)
        marco.pack()
        ttk.Label(marco, text="Datos del empleado", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        # Campos de texto/numéricos definidos en una sola tabla (evita repetir código).
        campos = [("Nombre:", self.var_nombre, 26), ("Apellidos:", self.var_apellidos, 26)]
        for fila, (etiqueta, variable, ancho) in enumerate(campos, start=1):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=4)
            ttk.Entry(marco, textvariable=variable, width=ancho).grid(row=fila, column=1, sticky="w", pady=4, padx=(12, 0))

        ttk.Label(marco, text="Cargo:").grid(row=3, column=0, sticky="nw", pady=4)
        self.lista_cargos = tk.Listbox(marco, height=3, width=27, exportselection=False,
                                       relief="solid", borderwidth=1, highlightthickness=0,
                                       selectbackground=COLOR_PRIMARIO, activestyle="none")
        self.lista_cargos.insert(tk.END, *self.CARGOS)
        self.lista_cargos.grid(row=3, column=1, sticky="w", pady=4, padx=(12, 0))

        ttk.Label(marco, text="Género:").grid(row=4, column=0, sticky="w", pady=4)
        genero = ttk.Frame(marco)
        genero.grid(row=4, column=1, sticky="w", pady=4, padx=(12, 0))
        for texto in ("Masculino", "Femenino"):
            ttk.Radiobutton(genero, text=texto, value=texto, variable=self.var_genero).pack(side=tk.LEFT, padx=(0, 10))

        numericos = [("Salario por día:", self.var_salario_dia),
                     ("Días trabajados (1-31):", self.var_dias),
                     ("Otros ingresos:", self.var_otros),
                     ("Pagos por salud:", self.var_salud),
                     ("Aporte pensiones:", self.var_pension)]
        for fila, (etiqueta, variable) in enumerate(numericos, start=5):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=4)
            if "Días" in etiqueta:
                ttk.Spinbox(marco, from_=1, to=31, textvariable=variable, width=8).grid(
                    row=fila, column=1, sticky="w", pady=4, padx=(12, 0))
            else:
                ttk.Entry(marco, textvariable=variable, width=16).grid(
                    row=fila, column=1, sticky="w", pady=4, padx=(12, 0))

        botones = ttk.Frame(marco)
        botones.grid(row=10, column=0, columnspan=2, pady=(14, 0))
        ttk.Button(botones, text="Guardar", style="Primario.TButton", command=self.guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.bind("<Return>", lambda _e: self.guardar())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.transient(padre)
        centrar(self, padre)
        self.grab_set()

    def guardar(self):
        nombre, apellidos = self.var_nombre.get().strip(), self.var_apellidos.get().strip()
        if not nombre or not apellidos:
            messagebox.showerror("Datos incompletos", "Debe escribir nombre y apellidos.", parent=self)
            return
        seleccion = self.lista_cargos.curselection()
        if not seleccion:
            messagebox.showerror("Datos incompletos", "Debe seleccionar un cargo.", parent=self)
            return

        try:
            salario_dia = leer_numero(self.var_salario_dia.get(), "Salario por día")
            dias = int(leer_numero(self.var_dias.get(), "Días trabajados"))
            otros = leer_numero(self.var_otros.get(), "Otros ingresos")
            salud = leer_numero(self.var_salud.get(), "Pagos por salud")
            pension = leer_numero(self.var_pension.get(), "Aporte pensiones")
        except ValueError as error:
            messagebox.showerror("Dato inválido", str(error), parent=self)
            return
        if not 1 <= dias <= 31:
            messagebox.showerror("Dato inválido", "Los días trabajados deben estar entre 1 y 31.", parent=self)
            return

        self.nomina.agregar_empleado(Empleado(nombre, apellidos, self.CARGOS[seleccion[0]],
                                              self.var_genero.get(), salario_dia, dias,
                                              otros, salud, pension))
        messagebox.showinfo("Empleado agregado", f"Se agregó a {nombre} {apellidos}.", parent=self)
        self.destroy()


class VentanaNomina(tk.Toplevel):
    def __init__(self, padre, nomina):
        super().__init__(padre)
        self.title("Nómina")
        self.configure(bg=COLOR_FONDO)

        marco = ttk.Frame(self, padding=12)
        marco.pack(fill=tk.BOTH, expand=True)
        tabla = ttk.Treeview(marco, columns=("nombre", "apellidos", "sueldo"), show="headings", height=9)
        for columna, titulo, ancho, ancla in (("nombre", "Nombre", 170, "w"),
                                              ("apellidos", "Apellidos", 170, "w"),
                                              ("sueldo", "Sueldo mensual", 170, "e")):
            tabla.heading(columna, text=titulo)
            tabla.column(columna, width=ancho, anchor=ancla)
        tabla.tag_configure("alterna", background=COLOR_FILA_ALTERNA)
        for i, e in enumerate(nomina.empleados):
            tabla.insert("", tk.END, tags=("alterna",) if i % 2 else (),
                         values=(e.nombre, e.apellidos, formato_dinero(e.calcular_salario_mensual())))
        tabla.pack(fill=tk.BOTH, expand=True)

        ttk.Label(marco, text=f"Total de la nómina: {formato_dinero(nomina.calcular_total())}",
                  style="Total.TLabel").pack(pady=(12, 2))
        self.bind("<Escape>", lambda _e: self.destroy())
        centrar(self, padre)


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de nómina")
        self.geometry("460x270")
        self.resizable(False, False)
        aplicar_estilo(self)
        self.nomina = Nomina()
        self.var_contador = tk.StringVar()

        banner = tk.Frame(self, bg=COLOR_PRIMARIO)
        banner.pack(fill=tk.X)
        tk.Label(banner, text="Sistema de nómina", bg=COLOR_PRIMARIO, fg="white",
                 font=(FAMILIA, 18, "bold")).pack(pady=(18, 2))
        tk.Label(banner, text="Use la barra de menús o los botones para comenzar.",
                 bg=COLOR_PRIMARIO, fg="#DCE7F3").pack(pady=(0, 16))

        ttk.Label(self, textvariable=self.var_contador, style="Titulo.TLabel").pack(pady=(18, 10))
        botones = ttk.Frame(self)
        botones.pack()
        ttk.Button(botones, text="Agregar empleado", style="Primario.TButton",
                   command=self.agregar_empleado).pack(side=tk.LEFT, padx=4)
        ttk.Button(botones, text="Calcular nómina", command=self.calcular_nomina).pack(side=tk.LEFT, padx=4)
        ttk.Button(botones, text="Guardar archivo", command=self.guardar_archivo).pack(side=tk.LEFT, padx=4)

        barra = tk.Menu(self)
        menu_empleados = tk.Menu(barra, tearoff=0)
        menu_empleados.add_command(label="Agregar empleado", command=self.agregar_empleado)
        barra.add_cascade(label="Empleados", menu=menu_empleados)
        menu_nomina = tk.Menu(barra, tearoff=0)
        menu_nomina.add_command(label="Calcular nómina", command=self.calcular_nomina)
        menu_nomina.add_command(label="Guardar archivo", command=self.guardar_archivo)
        menu_nomina.add_separator()
        menu_nomina.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Nómina", menu=menu_nomina)
        self.config(menu=barra)
        self.actualizar_contador()

    def actualizar_contador(self):
        cantidad = len(self.nomina.empleados)
        self.var_contador.set(f"Empleados registrados: {cantidad}")

    def agregar_empleado(self):
        ventana = VentanaAgregarEmpleado(self, self.nomina)
        self.wait_window(ventana)          # al cerrar el diálogo se refresca el contador
        self.actualizar_contador()

    def _hay_empleados(self):
        if not self.nomina.empleados:
            messagebox.showwarning("Sin empleados", "Primero debe agregar al menos un empleado.")
        return bool(self.nomina.empleados)

    def calcular_nomina(self):
        if self._hay_empleados():
            VentanaNomina(self, self.nomina)

    def guardar_archivo(self):
        if not self._hay_empleados():
            return
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta donde guardar Nómina.txt")
        if not carpeta:
            return
        try:
            ruta = self.nomina.guardar_archivo(carpeta)
        except OSError as error:
            messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo:\n{error}")
            return
        messagebox.showinfo("Archivo guardado", f"La nómina se guardó en:\n{ruta}")


if __name__ == "__main__":
    VentanaPrincipal().mainloop()
