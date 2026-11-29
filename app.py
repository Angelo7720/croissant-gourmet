
import gradio as gr
import numpy as np
import matplotlib.pyplot as plt

# =====================================
# CLASE INGREDIENTE
# =====================================
class Ingrediente:
    def __init__(self, nombre, stock):
        self.nombre = nombre
        self.stock = float(stock)


# =====================================
# CLASE RECETA
# =====================================
class Receta:
    def __init__(self, nombre, cantidades):
        self.nombre = nombre
        self.cantidades = cantidades


# =====================================
# CLASE CROISSANT
# =====================================
class Croissant:
    def __init__(self, nombre, receta):
        self.nombre = nombre
        self.receta = receta


# =====================================
# SISTEMA DE PRODUCCIÓN
# =====================================
class SistemaProduccion:

    def __init__(self):

        self.ingredientes = [
            "Harina", "Mantequilla", "Huevo",
            "Chocolate", "Queso"
        ]

        self.productos = [
            "Tradicional", "Chocolate", "Queso"
        ]

        self.matriz = np.array([
            [100, 110, 105],
            [30, 25, 28],
            [20, 18, 20],
            [0, 25, 0],
            [0, 0, 30]
        ])

    def calcular_consumo(self, produccion):
        return self.matriz @ np.array(produccion)

    def calcular_maximo(self, stocks):
        maximos = []

        for j in range(3):
            receta = self.matriz[:, j]
            usados = receta > 0
            maximo = np.floor(
                np.min(np.array(stocks)[usados] / receta[usados])
            )
            maximos.append(int(maximo))

        return maximos


# =====================================
# ANÁLISIS Y GRÁFICAS
# =====================================
class AnalizadorProduccion:

    def generar_grafica(self, stocks, consumo):

        restantes = np.array(stocks) - consumo

        x = np.arange(5)
        ancho = 0.25

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(x - ancho, stocks, ancho, label="Stock")
        ax.bar(x, consumo, ancho, label="Consumo")
        ax.bar(x + ancho, restantes, ancho, label="Restante")

        ax.set_xticks(x)
        ax.set_xticklabels([
            "Harina", "Mantequilla", "Huevo",
            "Chocolate", "Queso"
        ])

        ax.set_ylabel("Gramos")
        ax.set_title("Inventario de Croissant Gourmet")
        ax.legend()
        ax.grid(axis="y", alpha=0.3)

        plt.tight_layout()
        return fig


# =====================================
# CREAR OBJETOS
# =====================================
sistema = SistemaProduccion()
analizador = AnalizadorProduccion()


# =====================================
# FUNCIÓN PRINCIPAL
# =====================================
def ejecutar(tradicional, chocolate, queso,
             harina, mantequilla, huevo,
             stock_chocolate, stock_queso):

    produccion = [
        tradicional, chocolate, queso
    ]

    stocks = [
        harina, mantequilla, huevo,
        stock_chocolate, stock_queso
    ]

    valores = produccion + stocks

    if any(v is None for v in valores):
        return "Completa todos los campos.", None

    if any(v < 0 for v in valores):
        return "No se permiten valores negativos.", None

    if any(not float(v).is_integer() for v in produccion):
        return "La producción debe ser entera.", None

    consumo = sistema.calcular_consumo(produccion)

    restantes = np.array(stocks) - consumo

    reporte = """
🥐 CROISSANT GOURMET
SISTEMA DE PRODUCCIÓN
================================

PRODUCCIÓN PLANIFICADA:
"""

    for nombre, cantidad in zip(
        sistema.productos, produccion
    ):
        reporte += f"\n{nombre}: {int(cantidad)} unidades"

    reporte += f"\n\nTOTAL: {int(sum(produccion))} croissants"

    reporte += "\n\nCONSUMO DE INGREDIENTES:\n"

    for nombre, usado, stock, restante in zip(
        sistema.ingredientes, consumo, stocks, restantes
    ):
        reporte += (
            f"\n{nombre}:"
            f"\nConsumo: {usado:.0f} g"
            f"\nStock: {stock:.0f} g"
            f"\nRestante: {restante:.0f} g\n"
        )

    if np.all(consumo <= stocks):
        reporte += "\n✅ PRODUCCIÓN VIABLE"
    else:
        reporte += "\n❌ PRODUCCIÓN NO VIABLE"
        faltantes = np.maximum(consumo - stocks, 0)

        for nombre, falta in zip(
            sistema.ingredientes, faltantes
        ):
            if falta > 0:
                reporte += f"\nFaltan {falta:.0f} g de {nombre}"

    maximos = sistema.calcular_maximo(stocks)

    reporte += "\n\nPRODUCCIÓN MÁXIMA INDIVIDUAL:"

    for nombre, maximo in zip(
        sistema.productos, maximos
    ):
        reporte += f"\n{nombre}: {maximo} unidades"

    grafica = analizador.generar_grafica(
        stocks, consumo
    )

    return reporte, grafica


# =====================================
# INTERFAZ GRADIO
# =====================================
with gr.Blocks(
    theme=gr.themes.Soft(),
    title="Croissant Gourmet"
) as app:

    gr.Markdown("""
    # 🥐 CROISSANT GOURMET
    ### Sistema de planificación y optimización de producción

    Administra tus ingredientes, calcula el consumo
    y verifica la viabilidad de producción.
    """)

    gr.Markdown("## Producción deseada")

    with gr.Row():
        tradicional = gr.Number(
            label="Croissant tradicional",
            value=20,
            precision=0
        )

        chocolate = gr.Number(
            label="Croissant de chocolate",
            value=10,
            precision=0
        )

        queso = gr.Number(
            label="Croissant de queso",
            value=8,
            precision=0
        )

    gr.Markdown("## Inventario disponible (gramos)")

    with gr.Row():
        harina = gr.Number(label="Harina", value=20000)
        mantequilla = gr.Number(label="Mantequilla", value=5000)
        huevo = gr.Number(label="Huevo", value=4000)

    with gr.Row():
        stock_chocolate = gr.Number(
            label="Chocolate", value=2000
        )

        stock_queso = gr.Number(
            label="Queso", value=2500
        )

    boton = gr.Button(
        "CALCULAR PRODUCCIÓN",
        variant="primary"
    )

    resultado = gr.Textbox(
        label="Reporte de producción",
        lines=20
    )

    grafica = gr.Plot(label="Análisis de inventario")

    boton.click(
        fn=ejecutar,
        inputs=[
            tradicional, chocolate, queso,
            harina, mantequilla, huevo,
            stock_chocolate, stock_queso
        ],
        outputs=[resultado, grafica]
    )


app.launch()
