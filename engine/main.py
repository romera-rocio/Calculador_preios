import json
import pandas as pd

# ===============================
# FUNCIONES DE CARGA
# ===============================
def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_lista_precios(path="data/lista_precios.json"):
    df = pd.read_json(path)
    df.columns = [str(c).strip() for c in df.columns]
    return df

# ===============================
# FUNCIONES DE MENÚ NUMERADO
# ===============================
def mostrar_opciones_numeradas(titulo, opciones):
    print(f"\n--- {titulo} ---")
    for i, valor in enumerate(opciones, start=1):
        print(f"{i}) {valor}")
    seleccion = input("Seleccione el número: ").strip()
    if not seleccion.isdigit() or not (1 <= int(seleccion) <= len(opciones)):
        print("Opción inválida. Se selecciona la primera opción por defecto.")
        seleccion = "1"
    return opciones[int(seleccion)-1]

# ===============================
# FUNCIONES DE PRODUCTOS
# ===============================
def seleccionar_producto(df):
    df = df.reset_index(drop=True)
    print("\n--- Productos disponibles ---")
    for idx, row in df.iterrows():
        print(f"{idx+1}) {row['MARCA']} | {row['Descripción']} | SKU: {row['Codigo']} | Precio: {row['Precio']}")
    seleccion = input("Seleccione un producto (número): ").strip()
    if not seleccion.isdigit() or not (1 <= int(seleccion) <= len(df)):
        print("Opción inválida. Se selecciona el primero por defecto.")
        seleccion = "1"
    return df.loc[int(seleccion)-1].to_dict()

# ===============================
# INPUTS DEL USUARIO DESDE JSON CON COEFICIENTES
# ===============================
def solicitar_inputs_con_coeficientes():
    forma_pago_json = load_json("data/coeficientes_Forma_Pago.json")
    cliente_json = load_json("data/coeficientes_cliente.json")
    embalaje_json = load_json("data/coeficientes_Embalajes.json")
    parametros_globales = load_json("data/coeficientes_Parámetros_Globales.json")

    resultado = {}

    # --- Forma de Pago ---
    opciones_forma_pago = [f"{f['nombre']} ({f['cuotas']} cuotas)" for f in forma_pago_json]
    seleccion_forma_pago = mostrar_opciones_numeradas("Forma de Pago", opciones_forma_pago)
    coef_forma_pago = next(f for f in forma_pago_json if f"{f['nombre']} ({f['cuotas']} cuotas)" == seleccion_forma_pago)
    resultado["forma_pago"] = seleccion_forma_pago
    resultado["coef_forma_pago"] = coef_forma_pago

    # --- Tipo de Cliente ---
    opciones_cliente = [c["nombre"] for c in cliente_json]
    seleccion_cliente = mostrar_opciones_numeradas("Tipo de Cliente", opciones_cliente)
    coef_cliente = next(c for c in cliente_json if c["nombre"] == seleccion_cliente)
    resultado["tipo_cliente"] = seleccion_cliente
    resultado["coef_cliente"] = coef_cliente

    # --- Tipo de Embalaje ---
    opciones_embalaje = [e["Embalaje"] for e in embalaje_json]
    seleccion_embalaje = mostrar_opciones_numeradas("Tipo de Embalaje", opciones_embalaje)
    coef_embalaje = next(e for e in embalaje_json if e["Embalaje"] == seleccion_embalaje)
    resultado["embalaje"] = seleccion_embalaje
    resultado["coef_embalaje"] = coef_embalaje

    # --- Inputs manuales ---
    while True:
        desc = input("Descuento (%) opcional: ").strip()
        try:
            resultado["descuento"] = float(desc)
            break
        except ValueError:
            print("Ingrese un número válido.")

    while True:
        margen = input("Margen manual (%) opcional (ENTER si no aplica): ").strip()
        if margen == "":
            resultado["margen"] = None
            break
        try:
            resultado["margen"] = float(margen)
            break
        except ValueError:
            print("Ingrese un número válido.")

    resultado["parametros_globales"] = parametros_globales
    return resultado

# ===============================
# FUNCION PARA GUARDAR JSON
# ===============================
def guardar_seleccion_json(data, path="seleccion_usuario.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"\n✅ Selección guardada en {path}")

# ===============================
# MAIN
# ===============================
def main():
    df = load_lista_precios()

    while True:
        print("\n==============================")
        print("        SISTEMA DE PRECIOS")
        print("==============================")
        print("1) Seleccionar y calcular producto")
        print("2) Salir")
        opcion = input("Seleccione: ").strip()

        if opcion == "1":
            marcas = sorted(df["MARCA"].dropna().unique())
            marca_seleccionada = mostrar_opciones_numeradas("Seleccione Marca", marcas)
            df_filtrado = df[df["MARCA"] == marca_seleccionada]
            print(f"\nMarca seleccionada: {marca_seleccionada}")

            producto = seleccionar_producto(df_filtrado)
            print(f"\nProducto seleccionado: {producto['Descripción']} | SKU: {producto['Codigo']}")

            parametros = solicitar_inputs_con_coeficientes()

            # --- Guardar todo en JSON ---
            seleccion_final = {
                "marca": marca_seleccionada,
                "producto": producto,
                "parametros": parametros
            }
            guardar_seleccion_json(seleccion_final)

            print("\n⚠ Aquí se llamaría a la función de cálculo final usando los coeficientes")
            # calcular_precio_final(producto, parametros)

        elif opcion == "2":
            print("Saliendo...")
            break
        else:
            print("Opción inválida. Intente nuevamente.")

if __name__ == "__main__":
    main()
