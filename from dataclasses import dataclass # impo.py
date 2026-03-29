from dataclasses import dataclass  # importa decorador para crear clases de datos simples
from typing import Dict, List, Tuple, Optional  # importa tipos para hacer el código más claro


@dataclass
class Conexion:  # define una conexión entre dos estaciones
    destino: str  # nombre de la estación destino
    tiempo: int  # tiempo en minutos entre estaciones
    costo: int  # costo relativo o tarifa de ese tramo
    linea: str  # nombre o código de la línea


class SistemaTransporteInteligente:  # clase principal del sistema
    def __init__(self):  # constructor de la clase
        self.red: Dict[str, List[Conexion]] = {}  # grafo del sistema de transporte
        self.estaciones_congestionadas: set = set()  # conjunto de estaciones congestionadas
        self.lineas_expresas: set = set()  # conjunto de líneas preferidas o expresas

    def agregar_estacion(self, nombre: str):  # método para registrar una estación
        if nombre not in self.red:  # valida si la estación aún no existe
            self.red[nombre] = []  # crea la lista de conexiones de la estación

    def agregar_conexion(self, origen: str, destino: str, tiempo: int, costo: int, linea: str):  # agrega una conexión bidireccional
        self.agregar_estacion(origen)  # asegura que exista la estación origen
        self.agregar_estacion(destino)  # asegura que exista la estación destino

        self.red[origen].append(Conexion(destino, tiempo, costo, linea))  # agrega conexión de origen a destino
        self.red[destino].append(Conexion(origen, tiempo, costo, linea))  # agrega conexión de destino a origen

    def marcar_estacion_congestionada(self, estacion: str):  # registra una estación congestionada
        self.estaciones_congestionadas.add(estacion)  # guarda la estación en la base de conocimiento

    def marcar_linea_expresa(self, linea: str):  # registra una línea como expresa
        self.lineas_expresas.add(linea)  # guarda la línea en la base de conocimiento

    def buscar_rutas(self, origen: str, destino: str, max_profundidad: int = 8) -> List[List[Tuple[str, Optional[str]]]]:  # busca rutas posibles
        rutas_encontradas: List[List[Tuple[str, Optional[str]]]] = []  # lista donde se guardarán las rutas válidas

        def dfs(actual: str, meta: str, visitados: set, ruta_actual: List[Tuple[str, Optional[str]]], profundidad: int):  # función interna de búsqueda profunda
            if profundidad > max_profundidad:  # evita búsquedas demasiado largas
                return  # termina esta rama

            if actual == meta:  # si llegamos al destino
                rutas_encontradas.append(ruta_actual.copy())  # guarda una copia de la ruta
                return  # termina esta rama

            visitados.add(actual)  # marca la estación actual como visitada

            for conexion in self.red.get(actual, []):  # recorre conexiones de la estación actual
                if conexion.destino not in visitados:  # evita ciclos
                    ruta_actual.append((conexion.destino, conexion.linea))  # agrega siguiente paso a la ruta
                    dfs(conexion.destino, meta, visitados, ruta_actual, profundidad + 1)  # continúa buscando
                    ruta_actual.pop()  # deshace el último paso al regresar
            visitados.remove(actual)  # libera la estación para otras rutas

        dfs(origen, destino, set(), [(origen, None)], 0)  # inicia búsqueda desde el origen
        return rutas_encontradas  # devuelve todas las rutas encontradas

    def evaluar_ruta(self, ruta: List[Tuple[str, Optional[str]]]) -> Dict[str, int]:  # evalúa una ruta aplicando reglas lógicas
        tiempo_total = 0  # acumulador de tiempo
        costo_total = 0  # acumulador de costo
        transbordos = 0  # contador de cambios de línea
        penalizacion_congestion = 0  # penalización por estaciones congestionadas
        bonificacion_expresa = 0  # descuento por uso de líneas expresas

        linea_anterior = None  # guarda la línea usada en el tramo anterior

        for i in range(len(ruta) - 1):  # recorre cada tramo de la ruta
            estacion_actual = ruta[i][0]  # obtiene nombre de estación actual
            siguiente_estacion = ruta[i + 1][0]  # obtiene nombre de la siguiente estación
            linea_actual = ruta[i + 1][1]  # obtiene línea usada en el siguiente tramo

            conexiones = self.red.get(estacion_actual, [])  # obtiene conexiones desde la estación actual

            for conexion in conexiones:  # recorre cada conexión disponible
                if conexion.destino == siguiente_estacion and conexion.linea == linea_actual:  # valida que sea el tramo correcto
                    tiempo_total += conexion.tiempo  # suma tiempo del tramo
                    costo_total += conexion.costo  # suma costo del tramo

                    if linea_anterior is not None and linea_actual != linea_anterior:  # detecta cambio de línea
                        transbordos += 1  # incrementa contador de transbordos

                    if siguiente_estacion in self.estaciones_congestionadas:  # si la estación está congestionada
                        penalizacion_congestion += 8  # suma penalización fija

                    if linea_actual in self.lineas_expresas:  # si la línea es expresa
                        bonificacion_expresa += 3  # suma bonificación

                    linea_anterior = linea_actual  # actualiza línea previa
                    break  # termina porque ya encontró el tramo correcto

        penalizacion_transbordos = transbordos * 5  # regla: cada transbordo penaliza
        penalizacion_costo = costo_total * 1  # regla: el costo también pesa
        puntaje_final = tiempo_total + penalizacion_transbordos + penalizacion_congestion + penalizacion_costo - bonificacion_expresa  # función de evaluación

        return {  # devuelve métricas completas de la ruta
            "tiempo_total": tiempo_total,
            "costo_total": costo_total,
            "transbordos": transbordos,
            "penalizacion_congestion": penalizacion_congestion,
            "bonificacion_expresa": bonificacion_expresa,
            "puntaje_final": puntaje_final
        }

    def encontrar_mejor_ruta(self, origen: str, destino: str):  # obtiene la mejor ruta según las reglas
        rutas = self.buscar_rutas(origen, destino)  # busca todas las rutas posibles

        if not rutas:  # si no hay rutas
            return None  # devuelve vacío

        mejor_ruta = None  # guardará la mejor ruta encontrada
        mejor_evaluacion = None  # guardará la evaluación de la mejor ruta

        for ruta in rutas:  # recorre cada ruta encontrada
            evaluacion = self.evaluar_ruta(ruta)  # calcula su puntaje

            if mejor_evaluacion is None or evaluacion["puntaje_final"] < mejor_evaluacion["puntaje_final"]:  # compara contra la mejor actual
                mejor_ruta = ruta  # actualiza mejor ruta
                mejor_evaluacion = evaluacion  # actualiza mejor evaluación

        return mejor_ruta, mejor_evaluacion  # devuelve resultado final


def imprimir_ruta(ruta: List[Tuple[str, Optional[str]]]):  # función auxiliar para mostrar la ruta
    partes = []  # lista de segmentos de texto

    for i, paso in enumerate(ruta):  # recorre cada punto de la ruta
        estacion, linea = paso  # separa estación y línea
        if i == 0:  # si es el primer nodo
            partes.append(f"{estacion}")  # imprime solo la estación
        else:  # para los demás nodos
            partes.append(f"--[{linea}]--> {estacion}")  # imprime línea y estación

    return " ".join(partes)  # arma el texto completo


# ---------------------------
# EJEMPLO DE USO
# ---------------------------

sistema = SistemaTransporteInteligente()  # crea instancia del sistema

sistema.agregar_conexion("Portal Norte", "Calle 100", 10, 2, "L1")  # tramo línea L1
sistema.agregar_conexion("Calle 100", "Héroes", 8, 2, "L1")  # tramo línea L1
sistema.agregar_conexion("Héroes", "Av. Jiménez", 12, 2, "L1")  # tramo línea L1

sistema.agregar_conexion("Portal Norte", "Suba", 14, 2, "L2")  # tramo línea L2
sistema.agregar_conexion("Suba", "Av. Jiménez", 10, 2, "L2")  # tramo línea L2

sistema.agregar_conexion("Calle 100", "Museo Nacional", 15, 3, "L3")  # tramo línea L3
sistema.agregar_conexion("Museo Nacional", "Av. Jiménez", 5, 1, "L3")  # tramo línea L3

sistema.marcar_estacion_congestionada("Héroes")  # registra estación congestionada
sistema.marcar_linea_expresa("L2")  # registra línea L2 como expresa

resultado = sistema.encontrar_mejor_ruta("Portal Norte", "Av. Jiménez")  # consulta mejor ruta

if resultado is None:  # valida si hubo solución
    print("No se encontró una ruta disponible.")  # mensaje si no hay ruta
else:  # si sí encontró ruta
    ruta, evaluacion = resultado  # separa ruta y evaluación

    print("Mejor ruta encontrada:")  # imprime título
    print(imprimir_ruta(ruta))  # imprime detalle de ruta

    print("\nEvaluación:")  # imprime título de evaluación
    for clave, valor in evaluacion.items():  # recorre métricas
        print(f"{clave}: {valor}")  # imprime cada métrica