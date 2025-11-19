import os
import json


# =====================================================
# CARGAR FORMULAS.JSON
# =====================================================

def load_formulas(path="C:\\Proyectos\\Calculador_preios\\data\\formulas.json"):
    """
    Carga formulas.json y devuelve un dict.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontró el archivo formulas.json en: {path}")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


FORMULAS = load_formulas()


# =====================================================
# ACCESO A FÓRMULAS
# =====================================================

def get_formula(name: str) -> str:
    """
    Devuelve la fórmula en forma de string.
    """
    formula = FORMULAS.get(name)
    if formula is None:
        raise KeyError(f"No existe la fórmula '{name}' en formulas.json")
    return formula


# =====================================================
# EVALUADOR DE FÓRMULAS
# =====================================================

def evaluate_formula(name: str, variables: dict):
    """
    Evalúa una fórmula usando variables dinámicas.

    Ejemplo:
        evaluate_formula("precio_final", {
            "costo_total": 1200,
            "coef_final": 1.35
        })
    """
    formula = get_formula(name)

    try:
        # Eval segura: solo números y variables permitidas
        result = eval(formula, {"__builtins__": None}, variables)
        return result

    except Exception as e:
        raise ValueError(f"Error evaluando '{name}' con variables {variables}:\n{e}")


# =====================================================
# EVALUADOR SECUENCIAL (para fórmulas encadenadas)
# =====================================================

def evaluate_pipeline(sequence: list, variables: dict):
    """
    Evalúa varias fórmulas en orden.
    Ejemplo:

    evaluate_pipeline(
        sequence=["costo_total", "costo_con_comision", "precio_final"],
        variables={"precio": 1000, "costo_embalaje": 150, "comision": 0.07, "coef_final": 1.35}
    )

    Devuelve:
    {
        "costo_total": ...,
        "costo_con_comision": ...,
        "precio_final": ...
    }
    """
    outputs = {}

    for formula_name in sequence:
        # Mezcla variables iniciales + resultados previos
        context = {**variables, **outputs}

        val = evaluate_formula(formula_name, context)
        outputs[formula_name] = val

    return outputs


# =====================================================
# TEST
# =====================================================

if __name__ == "__main__":
    print("=== FÓRMULAS CARGADAS ===")
    for k in FORMULAS.keys():
        print(" -", k)

    print("\n=== PRUEBA RÁPIDA ===")
    test_vars = {
        "precio": 1000,
        "costo_embalaje": 100,
        "comision": 0.05,
        "coef_final": 1.4
    }

    try:
        print("costo_total =", evaluate_formula("costo_total", test_vars))
    except Exception as e:
        print("Error:", e)
