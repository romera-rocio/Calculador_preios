# engine.py
import os
import json
import pandas as pd
import unicodedata
from typing import Dict, Any, List

DATA_FOLDER = "data_json"

# -----------------------------
# Helpers para carga de JSON
# -----------------------------
def load_json(fname: str, folder: str = DATA_FOLDER) -> Any:
    path = os.path.join(folder, fname)
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontró: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_all_data(folder: str = DATA_FOLDER) -> Dict[str, Any]:
    """
    Carga todos los JSON esperados y devuelve un dict.
    """
    return {
        "lista_precios": load_json("lista_precios.json", folder),
        "coef_cliente": load_json("coeficientes_cliente.json", folder),
        "coef_comisiones": load_json("coeficientes_comisiones.json", folder),
        "coef_embalajes": load_json("coeficientes_Embalajes.json", folder),
        "coef_forma_pago": load_json("coeficientes_Forma_Pago.json", folder),
        "coef_globales": load_json("coeficientes_Parámetros_Globales.json", folder),
        "diccionario": load_json("diccionario.json", folder),
        "formulas": load_json("formulas.json", folder) if os.path.exists(os.path.join(folder, "formulas.json")) else {}
    }

# -----------------------------
# Normalizar nombres de columnas
# -----------------------------
def _slugify(name: str) -> str:
    # pasar a ascii, minúsculas, reemplazar espacios/ - por _
    if not isinstance(name, str):
        name = str(name)
    s = ''.join(ch for ch in unicodedata.normalize('NFKD', name) if not unicodedata.combining(ch))
    s = s.replace('%', 'pct')
    s = ''.join(c if (c.isalnum() or c in " _") else '_' for c in s)
    s = s.strip().lower().replace(' ', '_')
    s = s.replace('__', '_')
    if s == "":
        s = "col"
    return s

def df_from_lista(lista_precios: List[Dict[str,Any]], diccionario: Dict[str,str]) -> pd.DataFrame:
    """
    Convierte lista (json) a DataFrame y normaliza columnas usando diccionario (si existe).
    diccionario: puede mapear nombres originales a nombres amigables.
    También renombra columnas a formatos python-friendly.
    """
    df = pd.DataFrame(lista_precios)
    # aplicar diccionario simple: si diccionario tiene mapeos
    if isinstance(diccionario, dict):
        rename_map = {}
        for k,v in diccionario.items():
            # si la columna original existe en df, renombrar
            if k in df.columns:
                rename_map[k] = v
        if rename_map:
            df = df.rename(columns=rename_map)

    # crear un mapa de nuevos nombres "saneados"
    col_map = {}
    for c in df.columns:
        safe = _slugify(c)
        # evitar colisiones
        i = 1
        base = safe
        while safe in col_map.values():
            safe = f"{base}_{i}"
            i += 1
        col_map[c] = safe

    df = df.rename(columns=col_map)

    # convertir numéricos cuando posible
    for c in df.columns:
        try:
            df[c] = pd.to_numeric(df[c], errors="ignore")
        except Exception:
            pass

    return df

# -----------------------------
# Filtros y búsqueda
# -----------------------------
def list_brands(df: pd.DataFrame, brand_col_candidates: List[str] = None) -> List[str]:
    """
    Devuelve lista de marcas únicas. Busca columna "marca" si existe, o intenta heurística.
    """
    if brand_col_candidates is None:
        brand_col_candidates = ["marca", "brand", "brand_name"]
    col = next((c for c in brand_col_candidates if c in df.columns), None)
    if col is None:
        # intentar detectar columna con palabra 'marca'
        col = next((c for c in df.columns if 'marca' in c or 'brand' in c), None)
    if col is None:
        return []
    vals = df[col].dropna().astype(str).str.strip()
    return sorted(vals.unique().tolist())

def filter_by_brand(df: pd.DataFrame, marca: str, brand_col_candidates: List[str] = None) -> pd.DataFrame:
    if brand_col_candidates is None:
        brand_col_candidates = ["marca", "brand", "brand_name"]
    col = next((c for c in brand_col_candidates if c in df.columns), None)
    if col is None:
        col = next((c for c in df.columns if 'marca' in c or 'brand' in c), None)
    if col is None:
        return pd.DataFrame()
    mask = df[col].fillna("").astype(str).str.lower().str.contains(marca.lower())
    return df[mask].copy()

def search_text(df: pd.DataFrame, texto: str, cols: List[str] = None) -> pd.DataFrame:
    """
    Busca texto en varias columnas (sku, descripcion, modelo, marca).
    """
    if cols is None:
        possible = ["sku", "codigo", "descripcion", "descripcion_larga", "modelo", "marca"]
        cols = [c for c in possible if c in df.columns]
    texto = texto.lower().strip()
    if not cols:
        return pd.DataFrame()
    mask = False
    for c in cols:
        mask = mask | df[c].fillna("").astype(str).str.lower().str.contains(texto)
    return df[mask].copy()

def print_product_row(row: pd.Series, sku_col_candidates: List[str] = None):
    if sku_col_candidates is None:
        sku_col_candidates = ["sku", "codigo", "codigo_producto"]
    sku_col = next((c for c in sku_col_candidates if c in row.index), None)
    sku = row[sku_col] if sku_col else ""
    desc = row.get("descripcion") or row.get("name") or ""
    marca = row.get("marca") or ""
    costo = row.get("costo") or row.get("precio") or ""
    print("------------------------------------------------")
    print(f"SKU: {sku}")
    print(f"Descripción: {desc}")
    print(f"Marca: {marca}")
    print(f"Costo: {costo}")
    print("------------------------------------------------")
