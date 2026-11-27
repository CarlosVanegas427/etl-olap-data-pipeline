# ⚙️ Pipeline ETL Resiliente: OLAP / Cubos a Data Warehouse (Medallion Architecture)

Pipeline de Ingeniería de Datos desarrollado en **Python** que automatiza la extracción incremental, limpieza, validación de calidad y carga de información comercial hacia almacenamiento columnar (**Parquet**) y bases de datos relacionales (**PostgreSQL / SQLite**).

---

## 🏗️ Arquitectura del Pipeline

```mermaid
flowchart LR
    A[(Fuente OLAP / MDX o Simulador)] -->|Extracción Incremental + Escritura Atómica .tmp| B[Capa Bronze: CSV Raw]
    B -->|Pandas: Estandarización, Data Quality & KPIs| C[Capa Silver: Parquet]
    C -->|SQLAlchemy: Carga Batch + Agregación| D[(Capa Gold: PostgreSQL / SQLite)]
    D --> E[Consumo BI: Power BI / SQL]
