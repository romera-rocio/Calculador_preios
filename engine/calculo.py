import json
import pandas as pd
import traceback

# ============================================================
# 1. CARGAR JSON DE SELECCIÓN Y FORMULAS
# ============================================================

with open("data\\seleccion_usuario.json", "r", encoding="utf-8") as f:
    SEL = json.load(f)

with open("data\\formulas.json", "r", encoding="utf-8") as f:
    FORMULAS = json.load(f)

# ============================================================
# 2. ARMAR CONTEXTO BASE
# ============================================================

ctx = {}

# Producto
prod = SEL["producto"]
params = SEL["parametros"]

ctx["Descripcion"] = prod["Descripción"]
ctx["Codigo"] = prod["Codigo"]
ctx["SKU"] = prod["Codigo"]
ctx["Precio"] = prod["Precio"]
ctx["PVP"] = prod["PVP"]

# Cliente
coef_cliente = params["coef_cliente"]
ctx["coef_cliente"] = coef_cliente.get("coef_kira_dosificador", 1.0)

# Forma de pago
coef_pago = params["coef_forma_pago"]
ctx["coef_forma_pago"] = coef_pago.get("coef_kira_dosificador", 1.0)
ctx["coef_comision"] = coef_pago.get("comision", 0.0)
ctx["cuotas"] = coef_pago.get("cuotas", 1)

# Descuento
ctx["descuento_pct"] = params.get("descuento", 0.0)

# Embalaje
ctx["Embalaje_Precio"] = params["coef_embalaje"]["Precio"]

# Entregas (SI EXISTEN EN EL JSON SE USAN)
ctx["EntregaGravada"] = params.get("EntregaGravada", 0.0)
ctx["EntregaNoGravada"] = params.get("EntregaNoGravada", 0.0)

# Parámetros globales
for p in params["parametros_globales"]:
    nombre = p["Parámetro / nombre"].replace(" ", "_")
    ctx[nombre] = p["Valor / cuotas_texto"]

# Normalizar coeficientes IVA/IIBB
ctx["coef_iva"] = ctx.get("COEF_PARA_DEDUCIR_IVA", 0)
ctx["coef_iibb"] = ctx.get("INGRESOS_BRUTOS", 0)

# Otros
ctx["coef_comision_vendedor"] = 0.0  # se puede completar luego
ctx["Costo_Tipo"] = None  # si no viene en JSON

# ============================================================
# 3. MINIMA LISTA DE PRECIOS PARA SOPORTAR BÚSQUEDAS
# ============================================================

LP = pd.DataFrame([{
    "LP_Descripcion": ctx["Descripcion"],
    "LP_Precio": ctx["Precio"],
    "LP_PVP": ctx["PVP"]
}])

ctx["LP_Descripcion"] = LP["LP_Descripcion"]
ctx["LP_Precio"] = LP["LP_Precio"]
ctx["LP_PVP"] = LP["LP_PVP"]

# ============================================================
# 4. MOTOR DE EVALUACIÓN DE FORMULAS
# ============================================================

cache = {}

def resolver(nombre):
    """Evalúa una fórmula respetando dependencias y variables base."""
    if nombre in cache:
        return cache[nombre]

    if nombre in ctx and nombre not in FORMULAS:
        return ctx[nombre]

    info = FORMULAS[nombre]
    expr = info["formula_py"]

    # Resolver dependencias explícitas
    for v in info["variables"]:
        if v in FORMULAS:
            resolver(v)

    try:
        val = eval(expr, {}, ctx)
        cache[nombre] = val
        ctx[nombre] = val
        return val
    except Exception as e:
        print(f"\n❌ ERROR en fórmula '{nombre}':\n{expr}")
        print("Detalle:", traceback.format_exc())
        raise

# Resolver todas
for campo in FORMULAS:
    resolver(campo)

# ============================================================
# 5. CONSTRUIR LA FILA FINAL PARA EXCEL
# ============================================================

fila = {
    "Descripción": ctx["Descripcion"],
    "SKU ( artículos del combo)": ctx["SKU"],
    "Precio  SKU COSTO": ctx["Prod_CostoSKU"],
    "PRECIO  PVP PROVEEDOR": ctx["Prod_PVPProveedor"],
    "Costos": ctx["Costo_Total"],
    "PVP": ctx["PVP_Redondeado"],
    "Cantidad de Pagos": ctx["Cantidad_Pagos"],
    "Precio de Venta ( R)": ctx["Precio_Venta_R"],
    "Precio de Venta": ctx["Precio_Venta_Final"],
    "Porcentaje de Descuento SOBRE PVP": ctx["Descuento_Porcentaje"],
    "Valor de cada cuota": ctx["Valor_Cuota"],
    "Entrega a Domicilio incluida": ctx["EntregaGravada"] + ctx["EntregaNoGravada"],
    "rentabilidad": ctx["Rentabilidad_Pesos"],
    "rentabilidad % arriba/abajo": ctx["Rentabilidad_A_B"],
    "rentabilidad % abajo/arriba": ctx["Rentabilidad_B_A"],
    "costo": ctx["Costo_Total"],
    "comision": ctx["Comision_Pago"],
    "Entrega a Domicilio gravada": ctx["Entrega_Gravada"],
    "Entrega a Domicilio no gravada": ctx["Entrega_NoGravada"],
    "IVA A PAGAR": ctx["IVA_Pagar"],
    "IIBB": ctx["IIBB"],
    "a cobrar con impuestos incluidos": ctx["A_Cobrar_Con_Impuestos"],
    "a cobrar sin impuestos": ctx["A_Cobrar_Sin_Impuestos"],
    "Comision Vendedor": ctx["Comision_Vendedor"],
}

df = pd.DataFrame([fila])

df.to_excel("resultado_precios.xlsx", index=False)

print("\n✅ Excel generado correctamente: resultado_precios.xlsx")
