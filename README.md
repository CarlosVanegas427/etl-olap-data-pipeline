# ⚙️ Pipeline ETL Resiliente: OLAP / Cubos a Data Warehouse (Medallion Architecture)

Pipeline de Ingeniería de Datos desarrollado en **Python** que automatiza la extracción incremental, limpieza, validación de calidad y carga de información comercial hacia almacenamiento columnar (**Parquet**) y bases de datos relacionales (**PostgreSQL / SQLite**).

---

## 🏗️ Arquitectura del Pipeline

~~~mermaid
flowchart LR
    A[(Fuente OLAP / MDX o Simulador)] -->|Extracción Incremental + Escritura Atómica .tmp| B[Capa Bronze: CSV Raw]
    B -->|Pandas: Estandarización, Data Quality & KPIs| C[Capa Silver: Parquet]
    C -->|SQLAlchemy: Carga Batch + Agregación| D[(Capa Gold: PostgreSQL / SQLite)]
    D --> E[Consumo BI: Power BI / SQL]
~~~

## 🚀 Características Técnicas

* **Idempotencia e Incrementalidad (`extractor.py`):** Verifica los períodos ya extraídos antes de consultar la fuente, evitando reprocesamientos innecesarios.
* **Tolerancia a Fallos y Escritura Atómica:** Implementa reintentos automáticos con *backoff* progresivo ante caídas de red y escritura temporal (`.tmp` $\rightarrow$ `.csv`) para garantizar archivos íntegros.
* **Calidad de Datos (`transformer.py`):** Normalización de esquemas (`snake_case`), homologación de separadores decimales, filtrado de registros nulos/inválidos y cálculo de KPIs analíticos.
* **Almacenamiento Optimizado (`loader.py`):** Exportación en formato columnar **Parquet** (listo para Data Lakes en AWS S3) y carga estructurada a base de datos relacional con generación automática de Data Mart ejecutivo.

---

## 🛠️ Instalación y Ejecución

El proyecto incluye un generador de datos sintéticos integrado para ejecutarse sin necesidad de credenciales corporativas:

~~~bash
# 1. Clonar el repositorio (o descargar el ZIP desde GitHub)
git clone https://github.com/CarlosVanegas427/etl-olap-data-pipeline.git
cd etl-olap-data-pipeline

# 2. Instalar dependencias
# En Windows (usando el lanzador py):
py -m pip install -r requirements.txt

# En Linux / Mac (o Windows con Python en PATH):
# pip install -r requirements.txt

# 3. Ejecutar el pipeline completo (Extract -> Transform -> Load)
py main.py
~~~

---

## 👨‍💻 Autor

**Carlos Fernando Vanegas Alfonso**  
*Ingeniero de Datos & Especialista en Automatización e Inteligencia Artificial*  
[LinkedIn](https://www.linkedin.com/in/carlos-vanegas-0a2897218/) | [GitHub](https://github.com/CarlosVanegas427)
