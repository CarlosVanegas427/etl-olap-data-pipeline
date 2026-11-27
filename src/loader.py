import os
import logging
import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)


class WarehouseLoader:
    """Carga los datos transformados hacia PostgreSQL o SQLite local."""

    def __init__(self, db_url: str = "sqlite:///data/warehouse_analytics.db"):
        self.db_url = db_url
        if db_url.startswith("sqlite:///"):
            os.makedirs(os.path.dirname(db_url.replace("sqlite:///", "")), exist_ok=True)
        self.engine = create_engine(self.db_url)

    def cargar_datos(self, df: pd.DataFrame, table_name: str = "fact_market_sales"):
        logger.info(f"Cargando {len(df):,} registros en la tabla '{table_name}'...")
        df.to_sql(table_name, con=self.engine, if_exists="replace", index=False, chunksize=1000)

        # Crear tabla resumen (Data Mart) lista para consumo en Power BI
        resumen = (
            df.groupby(["anno", "trimestre", "canal_comercializacion", "titular"], as_index=False)
            .agg(
                total_unidades=("unidades", "sum"),
                ingresos_totales=("valor_total", "sum"),
                precio_promedio_global=("precio_unitario_calculado", "mean"),
            )
        )
        resumen.to_sql("mart_kpi_ejecutivo", con=self.engine, if_exists="replace", index=False)

        with self.engine.connect() as conn:
            total_db = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
            logger.info(f"Verificación en base de datos exitosa: {total_db:,} filas confirmadas.")
