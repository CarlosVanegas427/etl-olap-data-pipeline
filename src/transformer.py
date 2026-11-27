import os
import logging
import pandas as pd

logger = logging.getLogger(__name__)


class MarketDataTransformer:
    """Transforma, valida calidad de datos y enriquece los archivos extraídos."""

    def __init__(self, processed_dir: str):
        self.processed_dir = processed_dir
        os.makedirs(self.processed_dir, exist_ok=True)

    def transformar_y_consolidar(self, rutas_csv: list[str]) -> pd.DataFrame:
        if not rutas_csv:
            raise ValueError("No se recibieron archivos CSV para transformar.")

        dataframes = []
        for ruta in rutas_csv:
            df = pd.read_csv(ruta, sep=";", encoding="utf-8-sig")
            dataframes.append(df)

        df_total = pd.concat(dataframes, ignore_index=True)
        filas_iniciales = len(df_total)

        # 1. Estandarización de nombres de columnas (snake_case)
        df_total.columns = [c.strip().lower().replace(" ", "_") for c in df_total.columns]

        # 2. Conversión segura de columnas numéricas (soporta coma o punto decimal)
        cols_numericas = ["unidades", "valor_total", "valor_promedio", "valor_minimo", "valor_maximo"]
        for col in cols_numericas:
            if col in df_total.columns:
                df_total[col] = (
                    df_total[col]
                    .astype(str)
                    .str.replace(",", ".", regex=False)
                    .astype(float)
                )

        # 3. Reglas de Calidad de Datos (Data Quality)
        df_total = df_total.dropna(subset=["codigo_cum", "valor_total", "unidades"])
        df_total = df_total[(df_total["valor_total"] > 0) & (df_total["unidades"] > 0)]
        df_total = df_total.drop_duplicates(
            subset=["anno", "mes", "canal_comercializacion", "titular", "codigo_cum"]
        )

        # 4. Feature Engineering (KPIs analíticos)
        df_total["precio_unitario_calculado"] = (df_total["valor_total"] / df_total["unidades"]).round(4)
        df_total["dispersion_precio_pct"] = (
            ((df_total["valor_maximo"] - df_total["valor_minimo"]) / df_total["valor_promedio"]) * 100
        ).round(2)

        filas_finales = len(df_total)
        logger.info(
            f"Transformación completada: {filas_finales:,} filas válidas "
            f"({filas_iniciales - filas_finales:,} descartadas por calidad)."
        )

        # 5. Exportación a Parquet (formato columnar optimizado para Data Lakes / AWS)
        ruta_parquet = os.path.join(self.processed_dir, "market_analytics_consolidated.parquet")
        df_total.to_parquet(ruta_parquet, index=False, engine="pyarrow")
        logger.info(f"Dataset analítico guardado en: {ruta_parquet}")

        return df_total
