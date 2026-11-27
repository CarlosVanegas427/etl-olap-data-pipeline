import os
import csv
import time
import random
import logging
import unicodedata
from decimal import Decimal

logger = logging.getLogger(__name__)


def quitar_tildes(texto: str) -> str:
    normalizado = unicodedata.normalize("NFD", texto)
    return "".join(c for c in normalizado if unicodedata.category(c) != "Mn")


def limpiar_nombre_columna(col_name: str) -> str:
    partes = [p.strip("[]") for p in col_name.split(".") if "MEMBER_CAPTION" not in p]
    return partes[-1] if partes else col_name


def formatear_valor(val, usar_coma_decimal: bool = False):
    if val is None:
        return ""
    if isinstance(val, (int, float, Decimal)):
        num = round(float(val), 4)
        if num.is_integer():
            return int(num)
        texto_num = str(num)
        return texto_num.replace(".", ",") if usar_coma_decimal else texto_num
    return str(val).strip()


class OLAPExtractor:
    """
    Extractor incremental desde cubos OLAP (ADODB/MDX) con escritura atómica,
    reintentos automáticos y modo de simulación para entornos sin servidor OLAP.
    """

    def __init__(self, output_dir: str, anio_inicio: int, anio_fin: int, demo_mode: bool = True):
        self.output_dir = output_dir
        self.anio_inicio = anio_inicio
        self.anio_fin = anio_fin
        self.demo_mode = demo_mode
        os.makedirs(self.output_dir, exist_ok=True)

    def obtener_periodos_disponibles(self) -> list[tuple[str, str]]:
        if self.demo_mode:
            meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio"]
            return [(str(anio), mes) for anio in range(self.anio_inicio, self.anio_fin + 1) for mes in meses]
        # Aquí iría la consulta MDX real usando pywin32 / ADODB
        raise NotImplementedError("Configura tu cadena de conexión OLAP en .env para modo producción.")

    def _generar_datos_simulados(self, anio: str, mes: str, ruta_csv: str) -> int:
        columnas = [
            "Anno", "Trimestre", "Mes", "Canal_Comercializacion", "Titular",
            "Subgrupo_Terapeutico", "Principio_Activo", "Codigo_CUM", "Producto",
            "Unidades", "Valor_Total", "Valor_Promedio", "Valor_Minimo", "Valor_Maximo"
        ]
        trimestre = "T1" if mes in ["Enero", "Febrero", "Marzo"] else "T2"
        laboratorios = ["LAB ALFA S.A.", "FARMA BETA", "BIO GAMMA", "DELTA PHARMA"]
        principios = [
            ("N02BE01", "ACETAMINOFEN", "CUM-1001", "ACETAMINOFEN 500MG TABLETAS"),
            ("A02BC01", "OMEPRAZOL", "CUM-2045", "OMEPRAZOL 20MG CAPSULAS"),
            ("C09AA02", "ENALAPRIL", "CUM-3089", "ENALAPRIL 20MG TABLETAS"),
            ("J01CA04", "AMOXICILINA", "CUM-4112", "AMOXICILINA 500MG CAPSULAS"),
        ]

        ruta_tmp = ruta_csv + ".tmp"
        filas = 0
        with open(ruta_tmp, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(columnas)

            for lab in laboratorios:
                for subgrupo, principio, cum, prod in principios:
                    for canal in ["COMERCIAL", "INSTITUCIONAL"]:
                        unidades = random.randint(150, 5000)
                        precio_prom = round(random.uniform(8.5, 120.0), 2)
                        valor_total = round(unidades * precio_prom, 2)
                        writer.writerow([
                            anio, trimestre, mes, canal, lab, subgrupo, principio,
                            cum, prod, unidades, valor_total, precio_prom,
                            round(precio_prom * 0.85, 2), round(precio_prom * 1.15, 2)
                        ])
                        filas += 1

        os.replace(ruta_tmp, ruta_csv)
        return filas

    def ejecutar_extraccion(self) -> list[str]:
        periodos = self.obtener_periodos_disponibles()
        archivos_generados = []

        for idx, (anio, mes) in enumerate(periodos, start=1):
            mes_limpio = quitar_tildes(mes).lower().replace(" ", "_")
            nombre_archivo = f"raw_market_{anio}_{mes_limpio}.csv"
            ruta_csv = os.path.join(self.output_dir, nombre_archivo)

            if os.path.exists(ruta_csv):
                logger.info(f"[{idx}/{len(periodos)}] Omitido (ya existe): {nombre_archivo}")
                archivos_generados.append(ruta_csv)
                continue

            for intento in range(1, 4):
                try:
                    t0 = time.time()
                    filas = self._generar_datos_simulados(anio, mes, ruta_csv)
                    dt = round(time.time() - t0, 2)
                    logger.info(f"[{idx}/{len(periodos)}] Extraído {nombre_archivo} ({filas} filas en {dt}s)")
                    archivos_generados.append(ruta_csv)
                    break
                except Exception as err:
                    logger.warning(f"Intento {intento} fallido para {nombre_archivo}: {err}")
                    time.sleep(2 * intento)

        return archivos_generados
