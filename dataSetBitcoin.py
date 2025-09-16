import pandas as pd
import mplfinance as mpf

# ===========================
# 1. CARGAR EL CSV
# ===========================
# Cambia la ruta si tu archivo está en otra carpeta
df = pd.read_csv("C:\\Users\\Asus\\Downloads\\BITCOIN\\JS_5m.csv")

# ===========================
# 2. CONVERTIR OPEN_TIME A DATETIME
# ===========================
# Como open_time ya viene en formato de fecha y hora, solo lo convertimos a datetime
df["Datetime"] = pd.to_datetime(df["open_time"], errors="coerce")

# ===========================
# 3. CÁLCULO DE SMA20 Y SMA50
# ===========================
df["SMA20"] = df["close_price"].rolling(window=20).mean()
df["SMA50"] = df["close_price"].rolling(window=50).mean()

# ===========================
# 4. PREPARAR DATA PARA MplFinance
# ===========================
# Renombrar columnas para que mplfinance las entienda
df_candles = df[["Datetime", "open_price", "high_price", "low_price", "close_price", "volume"]]
df_candles.rename(columns={
    "open_price": "Open",
    "high_price": "High",
    "low_price": "Low",
    "close_price": "Close",
    "volume": "Volume"
}, inplace=True)

# Establecer Datetime como índice (requerido por mplfinance)
df_candles.set_index("Datetime", inplace=True)

# ===========================
# 5. CREAR GRÁFICO DE VELAS + SMA20 Y SMA50
# ===========================
# Definir las SMA que queremos graficar
sma_lines = [20, 50]

# Graficar las últimas 200 velas para mejor visualización
mpf.plot(
    df_candles.tail(200),  # Puedes cambiar el número para ver más o menos velas
    type="candle",
    volume=True,
    mav=sma_lines,  # Muestra SMA20 y SMA50
    style="yahoo",
    title="Gráfico de Velas con SMA20 y SMA50 (5m)",
    ylabel="Precio",
    ylabel_lower="Volumen"
)
