

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# ==================================
# CLASES DEL PROYECTO
# ==================================

class Ingrediente:
    def __init__(self, nombre, stock):
        self.nombre = nombre
        self.stock = float(stock)


class Receta:
    def __init__(self, nombre, cantidades):
        self.nombre = nombre
        self.cantidades = cantidades


class Croissant:
    def __init__(self, nombre, receta):
        self.nombre = nombre
        self.receta = receta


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


# ==================================
# SISTEMA Y CONFIGURACIÓN
# ==================================

sistema = SistemaProduccion()

st.set_page_config(
    page_title="Croissant Gourmet",
    page_icon="🥐",
    layout="wide"
)

st.title("🥐 CROISSANT GOURMET")
st.subheader("Sistema de planificación y optimización de producción")

st.write(
    "Administra tus ingredientes, calcula el consumo "
    "y verifica la viabilidad de producción."
)

st.divider()

# ==================================
# DATOS DE PRODUCCIÓN
# ==================================

st.header("📋 Producción deseada")

col1, col2, col3 = st.columns(3)

with col1:
    tradicional = st.number_input(
        "Croissant tradicional", min_value=0, step=1, value=20
    )

with col2:
    chocolate = st.number_input(
        "Croissant de chocolate", min_value=0, step=1, value=10
    )

with col3:
    queso = st.number_input(
        "Croissant de queso", min_value=0, step=1, value=8
    )

st.header("📦 Inventario disponible (gramos)")

col1, col2, col3 = st.columns(3)

with col1:
    harina = st.number_input("Harina (g)", min_value=0, value=20000)

with col2:
    mantequilla = st.number_input("Mantequilla (g)", min_value=0, value=5000)

with col3:
    huevo = st.number_input("Huevo (g)", min_value=0, value=4000)

col1, col2 = st.columns(2)

with col1:
    stock_chocolate = st.number_input(
        "Chocolate (g)", min_value=0, value=2000
    )

with col2:
    stock_queso = st.number_input(
        "Queso (g)", min_value=0, value=2500
    )

# ==================================
# CÁLCULO
# ==================================

if st.button("🧮 CALCULAR PRODUCCIÓN", type="primary"):

    produccion = [tradicional, chocolate, queso]

    stocks = [
        harina, mantequilla, huevo,
        stock_chocolate, stock_queso
    ]

    consumo = sistema.calcular_consumo(produccion)
    restantes = np.array(stocks) - consumo

    st.divider()
    st.header("📊 Resultados")

    st.metric("Total de croissants", int(sum(produccion)))

    if np.all(consumo <= stocks):
        st.success("PRODUCCIÓN VIABLE: hay suficiente inventario.")
    else:
        st.error("PRODUCCIÓN NO VIABLE: inventario insuficiente.")

    st.subheader("Consumo de ingredientes")

    datos = []

    for nombre, usado, stock, restante in zip(
        sistema.ingredientes, consumo, stocks, restantes
    ):
        datos.append({
            "Ingrediente": nombre,
            "Consumo (g)": round(float(usado), 2),
            "Stock (g)": round(float(stock), 2),
            "Restante (g)": round(float(restante), 2)
        })

    st.dataframe(datos, use_container_width=True)

    if not np.all(consumo <= stocks):
        st.subheader("Ingredientes faltantes")

        for nombre, falta in zip(
            sistema.ingredientes,
            np.maximum(consumo - stocks, 0)
        ):
            if falta > 0:
                st.warning(f"Faltan {falta:.0f} g de {nombre}")

    st.subheader("📈 Gráfica de inventario")

    fig, ax = plt.subplots(figsize=(10, 5))

    x = np.arange(5)
    ancho = 0.25

    ax.bar(x - ancho, stocks, ancho, label="Stock")
    ax.bar(x, consumo, ancho, label="Consumo")
    ax.bar(x + ancho, restantes, ancho, label="Restante")

    ax.set_xticks(x)
    ax.set_xticklabels(sistema.ingredientes)
    ax.set_ylabel("Gramos")
    ax.set_title("Análisis de inventario")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Producción máxima individual")

    maximos = sistema.calcular_maximo(stocks)

    for nombre, maximo in zip(sistema.productos, maximos):
        st.write(f"**{nombre}:** {maximo} unidades")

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
