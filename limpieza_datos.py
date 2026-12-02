import streamlit as st
import pandas as pd

st.set_page_config(page_title="Limpieza de Datos")
st.title("Limpieza de Datos")
st.write("Esta aplicación permite limpiar y explorar un conjunto de datos.")

ruta = "https://github.com/sagnydiaz95261-glitch/fundamentos-de-programacion-/raw/refs/heads/main/data_prueba.csv"
try:
	df = pd.read_csv(ruta)
	st.dataframe(df.head())
except Exception as error:
	st.error(f"No se pudo cargar el archivo CSV: {error}")
