import logging
from src.extractor import OLAPExtractor
from src.transformer import MarketDataTransformer
from src.loader import WarehouseLoader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)


def run_pipeline():
    extractor = OLAPExtractor(
        output_dir="data/raw",
        anio_inicio=2024,
        anio_fin=2025,
        demo_mode=True
    )
    archivos_raw = extractor.ejecutar_extraccion()

    transformer = MarketDataTransformer(processed_dir="data/processed")
    df_clean = transformer.transformar_y_consolidar(archivos_raw)

    loader = WarehouseLoader(db_url="sqlite:///data/warehouse_analytics.db")
    loader.cargar_datos(df_clean)


if __name__ == "__main__":
    run_pipeline()
