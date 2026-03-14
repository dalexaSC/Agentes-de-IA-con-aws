"""
Pruebas unitarias para las herramientas del agente AWS.
Ejecutar con: pytest tests/test_agent.py -v
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import estimar_costo_lambda, recomendar_arquitectura, buscar_servicio_aws, comparar_instancias_ec2


# ---------------------------------------------------------------------------
# estimar_costo_lambda
# ---------------------------------------------------------------------------

class TestEstimarCostoLambda:

    def test_retorna_dict(self):
        result = estimar_costo_lambda(1_000_000, 200.0, 128)
        assert isinstance(result, dict)

    def test_claves_presentes(self):
        result = estimar_costo_lambda(1_000_000, 200.0, 128)
        claves = {"invocaciones", "duracion_ms", "memoria_mb", "gb_segundos_total",
                  "costo_solicitudes_usd", "costo_computo_usd", "costo_total_usd", "nota"}
        assert claves.issubset(result.keys())

    def test_costo_total_es_float(self):
        result = estimar_costo_lambda(5_000_000, 300.0, 256)
        assert isinstance(result["costo_total_usd"], float)

    def test_free_tier_sin_costo(self):
        # Dentro del free tier: 1M invocaciones, 128 MB, 100 ms → ~12,800 GB-s < 400,000
        result = estimar_costo_lambda(1_000_000, 100.0, 128)
        assert result["costo_solicitudes_usd"] == 0.0
        assert result["costo_computo_usd"] == 0.0
        assert result["costo_total_usd"] == 0.0

    def test_costo_positivo_sobre_free_tier(self):
        result = estimar_costo_lambda(10_000_000, 500.0, 512)
        assert result["costo_total_usd"] > 0

    def test_invocaciones_cero(self):
        result = estimar_costo_lambda(0, 200.0, 128)
        assert result["costo_total_usd"] == 0.0

    def test_duracion_cero(self):
        result = estimar_costo_lambda(5_000_000, 0.0, 128)
        assert result["costo_computo_usd"] == 0.0

    def test_memoria_minima(self):
        result = estimar_costo_lambda(1_000_000, 200.0, 128)
        assert result["memoria_mb"] == 128

    def test_memoria_maxima(self):
        result = estimar_costo_lambda(1_000_000, 200.0, 10240)
        assert result["memoria_mb"] == 10240

    def test_valores_negativos_invocaciones(self):
        # Invocaciones negativas deben resultar en costo 0 (max con 0)
        result = estimar_costo_lambda(-100, 200.0, 128)
        assert result["costo_solicitudes_usd"] == 0.0
        assert result["costo_total_usd"] == 0.0


# ---------------------------------------------------------------------------
# recomendar_arquitectura
# ---------------------------------------------------------------------------

class TestRecomendarArquitectura:

    CASOS_VALIDOS = ["api_rest", "streaming", "ml_inference", "static_web", "batch"]

    def test_retorna_dict(self):
        result = recomendar_arquitectura("api_rest")
        assert isinstance(result, dict)

    def test_claves_presentes(self):
        result = recomendar_arquitectura("api_rest")
        assert "titulo" in result
        assert "servicios" in result
        assert "descripcion" in result
        assert "buenas_practicas" in result

    def test_servicios_es_lista(self):
        result = recomendar_arquitectura("streaming")
        assert isinstance(result["servicios"], list)
        assert len(result["servicios"]) > 0

    def test_buenas_practicas_es_lista(self):
        result = recomendar_arquitectura("batch")
        assert isinstance(result["buenas_practicas"], list)

    @pytest.mark.parametrize("caso", CASOS_VALIDOS)
    def test_todos_los_casos_validos(self, caso):
        result = recomendar_arquitectura(caso)
        assert "error" not in result
        assert "titulo" in result

    def test_caso_invalido_retorna_error(self):
        result = recomendar_arquitectura("caso_inexistente")
        assert "error" in result

    def test_caso_invalido_incluye_casos_validos(self):
        result = recomendar_arquitectura("xyz")
        assert "casos_validos" in result
        assert isinstance(result["casos_validos"], list)

    def test_input_vacio_retorna_error(self):
        result = recomendar_arquitectura("")
        assert "error" in result

    def test_case_insensitive(self):
        result = recomendar_arquitectura("API_REST")
        assert "error" not in result
        assert "titulo" in result

    def test_espacios_en_input(self):
        result = recomendar_arquitectura("  api_rest  ")
        assert "error" not in result


# ---------------------------------------------------------------------------
# buscar_servicio_aws
# ---------------------------------------------------------------------------

class TestBuscarServicioAws:

    CATEGORIAS_VALIDAS = ["compute", "storage", "database", "ai", "networking"]

    def test_retorna_dict(self):
        result = buscar_servicio_aws("compute")
        assert isinstance(result, dict)

    def test_claves_presentes(self):
        result = buscar_servicio_aws("compute")
        assert "categoria" in result
        assert "servicios" in result

    def test_servicios_es_lista_no_vacia(self):
        result = buscar_servicio_aws("storage")
        assert isinstance(result["servicios"], list)
        assert len(result["servicios"]) > 0

    def test_cada_servicio_tiene_nombre_descripcion_uso(self):
        result = buscar_servicio_aws("database")
        for servicio in result["servicios"]:
            assert "nombre" in servicio
            assert "descripcion" in servicio
            assert "uso" in servicio

    @pytest.mark.parametrize("categoria", CATEGORIAS_VALIDAS)
    def test_todas_las_categorias_validas(self, categoria):
        result = buscar_servicio_aws(categoria)
        assert "error" not in result
        assert "servicios" in result

    def test_categoria_invalida_retorna_error(self):
        result = buscar_servicio_aws("categoria_inexistente")
        assert "error" in result

    def test_categoria_invalida_incluye_categorias_validas(self):
        result = buscar_servicio_aws("xyz")
        assert "categorias_validas" in result
        assert isinstance(result["categorias_validas"], list)

    def test_input_vacio_retorna_error(self):
        result = buscar_servicio_aws("")
        assert "error" in result

    def test_case_insensitive(self):
        result = buscar_servicio_aws("COMPUTE")
        assert "error" not in result

    def test_espacios_en_input(self):
        result = buscar_servicio_aws("  ai  ")
        assert "error" not in result


# ---------------------------------------------------------------------------
# comparar_instancias_ec2
# ---------------------------------------------------------------------------

class TestCompararInstanciasEc2:

    def test_retorna_dict(self):
        result = comparar_instancias_ec2("t3.micro", "t3.small")
        assert isinstance(result, dict)

    def test_claves_presentes(self):
        result = comparar_instancias_ec2("t3.micro", "t3.small")
        assert "instancia_1" in result
        assert "instancia_2" in result
        assert "comparacion" in result
        assert "nota" in result

    def test_instancia_1_tiene_campos_correctos(self):
        result = comparar_instancias_ec2("t3.micro", "t3.small")
        i1 = result["instancia_1"]
        assert "tipo" in i1
        assert "vcpus" in i1
        assert "ram_gb" in i1
        assert "precio_hora_usd" in i1
        assert "precio_mes_usd" in i1

    def test_comparacion_tiene_campos_correctos(self):
        result = comparar_instancias_ec2("t3.micro", "t3.small")
        comp = result["comparacion"]
        assert "diferencia_precio_hora_usd" in comp
        assert "mas_economica" in comp
        assert "mismos_vcpus" in comp
        assert "diferencia_ram_gb" in comp

    def test_precio_mes_es_aproximadamente_730_horas(self):
        result = comparar_instancias_ec2("t3.micro", "t3.small")
        i1 = result["instancia_1"]
        assert abs(i1["precio_mes_usd"] - round(i1["precio_hora_usd"] * 730, 2)) < 0.01

    def test_instancia_invalida_retorna_error(self):
        result = comparar_instancias_ec2("t3.micro", "x99.gigante")
        assert "error" in result

    def test_ambas_instancias_invalidas_retorna_error(self):
        result = comparar_instancias_ec2("fake.small", "otro.tipo")
        assert "error" in result
        assert "instancias_disponibles" in result

    def test_instancias_invalidas_incluye_lista_disponibles(self):
        result = comparar_instancias_ec2("fake.small", "t3.micro")
        assert "instancias_disponibles" in result
        assert isinstance(result["instancias_disponibles"], list)
        assert len(result["instancias_disponibles"]) > 0

    def test_misma_instancia_diferencia_precio_cero(self):
        result = comparar_instancias_ec2("t3.micro", "t3.micro")
        assert result["comparacion"]["diferencia_precio_hora_usd"] == 0.0

    def test_misma_instancia_mismos_vcpus(self):
        result = comparar_instancias_ec2("m5.large", "m5.large")
        assert result["comparacion"]["mismos_vcpus"] is True

    def test_mas_economica_es_la_correcta(self):
        result = comparar_instancias_ec2("t3.nano", "t3.2xlarge")
        assert result["comparacion"]["mas_economica"] == "t3.nano"

    def test_case_insensitive(self):
        result = comparar_instancias_ec2("T3.MICRO", "T3.SMALL")
        assert "error" not in result
        assert "instancia_1" in result

    def test_espacios_en_input(self):
        result = comparar_instancias_ec2("  t3.micro  ", "  t3.small  ")
        assert "error" not in result

    def test_input_vacio_retorna_error(self):
        result = comparar_instancias_ec2("", "t3.micro")
        assert "error" in result

    @pytest.mark.parametrize("i1,i2", [
        ("t3.micro", "t3.large"),
        ("m5.large", "c5.large"),
        ("r5.xlarge", "m5.xlarge"),
        ("t4g.micro", "t3.micro"),
    ])
    def test_pares_validos_conocidos(self, i1, i2):
        result = comparar_instancias_ec2(i1, i2)
        assert "error" not in result
        assert result["instancia_1"]["tipo"] == i1
        assert result["instancia_2"]["tipo"] == i2
