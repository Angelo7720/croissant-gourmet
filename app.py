
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Croissant Gourmet",
    page_icon="🥐",
    layout="wide"
)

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
                np.min(
                    np.array(stocks)[usados] /
                    receta[usados]
                )
            )

            maximos.append(int(maximo))

        return maximos


# ==================================
# SISTEMA PRINCIPAL
# ==================================

sistema = SistemaProduccion()

st.title("🥐 CROISSANT GOURMET")
st.subheader("Sistema de planificación y optimización de producción")

st.write(
    "Administra tus ingredientes, calcula el consumo "
    "y verifica la viabilidad de producción."
)

st.divider()

# ==================================
# PRODUCCIÓN DESEADA
# ==================================

st.header("📋 Producción deseada")

col1, col2, col3 = st.columns(3)

with col1:
    tradicional = st.number_input(
        "Croissant tradicional",
        min_value=0,
        step=1,
        value=20
    )

with col2:
    chocolate = st.number_input(
        "Croissant de chocolate",
        min_value=0,
        step=1,
        value=10
    )

with col3:
    queso = st.number_input(
        "Croissant de queso",
        min_value=0,
        step=1,
        value=8
    )

# ==================================
# INVENTARIO
# ==================================

st.header("📦 Inventario disponible (gramos)")

col1, col2, col3 = st.columns(3)

with col1:
    harina = st.number_input(
        "Harina (g)", min_value=0, value=20000
    )

with col2:
    mantequilla = st.number_input(
        "Mantequilla (g)", min_value=0, value=5000
    )

with col3:
    huevo = st.number_input(
        "Huevo (g)", min_value=0, value=4000
    )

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
# CÁLCULOS Y RESULTADOS
# ==================================

if st.button("🧮 CALCULAR PRODUCCIÓN", type="primary"):

    produccion = [
        tradicional,
        chocolate,
        queso
    ]

    stocks = np.array([
        harina,
        mantequilla,
        huevo,
        stock_chocolate,
        stock_queso
    ])

    consumo = sistema.calcular_consumo(produccion)
    restantes = stocks - consumo

    viable = np.all(consumo <= stocks)

    st.divider()
    st.header("📊 Resultados")

    st.metric(
        "Total de croissants",
        int(sum(produccion))
    )

    if viable:
        st.success(
            "PRODUCCIÓN VIABLE: hay suficiente inventario."
        )
    else:
        st.error(
            "PRODUCCIÓN NO VIABLE: inventario insuficiente."
        )

    # Tabla de consumo

    st.subheader("Consumo de ingredientes")

    datos = []

    for nombre, usado, stock, restante in zip(
        sistema.ingredientes,
        consumo,
        stocks,
        restantes
    ):
        datos.append({
            "Ingrediente": nombre,
            "Consumo (g)": float(usado),
            "Stock (g)": float(stock),
            "Restante (g)": float(restante)
        })

    st.dataframe(
        datos,
        use_container_width=True
    )

    # Ingredientes faltantes

    if not viable:

        st.subheader("⚠️ Ingredientes faltantes")

        faltantes = np.maximum(consumo - stocks, 0)

        for nombre, falta in zip(
            sistema.ingredientes,
            faltantes
        ):
            if falta > 0:
                st.warning(
                    f"Faltan {falta:.0f} g de {nombre}"
                )

    # Gráfica

    st.subheader("📈 Gráfica de inventario")

    fig, ax = plt.subplots(figsize=(10, 5))

    x = np.arange(5)
    ancho = 0.25

    ax.bar(
        x - ancho,
        stocks,
        ancho,
        label="Stock"
    )

    ax.bar(
        x,
        consumo,
        ancho,
        label="Consumo"
    )

    ax.bar(
        x + ancho,
        restantes,
        ancho,
        label="Restante"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(sistema.ingredientes)
    ax.set_ylabel("Gramos")
    ax.set_title("Análisis de inventario")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Producción máxima

    st.subheader("Producción máxima individual")

    maximos = sistema.calcular_maximo(stocks)

    for nombre, maximo in zip(
        sistema.productos,
        maximos
    ):
        st.write(
            f"**{nombre}:** {maximo} unidades"
        )
