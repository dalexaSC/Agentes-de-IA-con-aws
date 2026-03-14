"""
Property-based tests para DebugCollector.
Ejecutar con: pytest tests/test_debug_collector.py -v
Requiere: pip install hypothesis
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from hypothesis import given, settings, strategies as st

from debug_collector import DebugCollector, ToolCallRecord


# ---------------------------------------------------------------------------
# Estrategias de generación
# ---------------------------------------------------------------------------

tool_name_st = st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters="_"))
arguments_st = st.dictionaries(
    keys=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=("Lu", "Ll"))),
    values=st.one_of(st.integers(), st.floats(allow_nan=False, allow_infinity=False), st.text(max_size=30)),
    max_size=5,
)
elapsed_st = st.floats(min_value=-1000.0, max_value=10000.0, allow_nan=False, allow_infinity=False)


def make_record_strategy():
    return st.builds(
        lambda name, args, ms: (name, args, ms),
        tool_name_st,
        arguments_st,
        elapsed_st,
    )


# ---------------------------------------------------------------------------
# Property 1: Toggle idempotente
# Validates: Requirements 1.5, 1.6
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 1: Toggle idempotente
@settings(max_examples=100)
@given(initial_state=st.booleans())
def test_toggle_idempotente(initial_state: bool):
    """enable() cuando ya está activo no cambia el estado; disable() cuando ya está inactivo tampoco."""
    collector = DebugCollector()

    # Establecer estado inicial
    if initial_state:
        collector.enable()
    else:
        collector.disable()

    assert collector.enabled == initial_state

    # Llamar de nuevo la misma operación — debe ser idempotente
    if initial_state:
        collector.enable()
        assert collector.enabled is True
    else:
        collector.disable()
        assert collector.enabled is False


# ---------------------------------------------------------------------------
# Property 2: Reset limpia registros
# Validates: Requirements 4.1, 4.2
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 2: Reset limpia registros
@settings(max_examples=100)
@given(calls=st.lists(make_record_strategy(), min_size=0, max_size=20))
def test_reset_limpia_registros(calls):
    """reset() deja records vacío para cualquier cantidad de registros previos."""
    collector = DebugCollector()
    collector.enable()

    for name, args, ms in calls:
        collector.record_call(name, args, ms)

    collector.reset()
    assert collector.records == []


# ---------------------------------------------------------------------------
# Property 3: Record solo cuando activo
# Validates: Requirements 2.5
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 3: Record solo cuando activo
@settings(max_examples=100)
@given(calls=st.lists(make_record_strategy(), min_size=1, max_size=20))
def test_record_solo_cuando_activo(calls):
    """Con el colector desactivado, records permanece vacío tras cualquier secuencia de record_call."""
    collector = DebugCollector()
    # El colector inicia desactivado; no llamamos enable()

    for name, args, ms in calls:
        collector.record_call(name, args, ms)

    assert collector.records == []


# ---------------------------------------------------------------------------
# Property 4: Registro completo de llamadas
# Validates: Requirements 2.1, 2.2, 2.3
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 4: Registro completo de llamadas
@settings(max_examples=100)
@given(calls=st.lists(make_record_strategy(), min_size=0, max_size=20))
def test_registro_completo(calls):
    """N llamadas con el colector activo producen exactamente N registros con los campos correctos."""
    collector = DebugCollector()
    collector.enable()

    for name, args, ms in calls:
        collector.record_call(name, args, ms)

    records = collector.records
    assert len(records) == len(calls)

    for record in records:
        assert isinstance(record.tool_name, str)
        assert isinstance(record.arguments, dict)
        assert record.elapsed_ms >= 0.0


# ---------------------------------------------------------------------------
# Property 5: Bloque de debug contiene todos los registros
# Validates: Requirements 3.2, 3.4
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 5: Bloque de debug contiene todos los registros
@settings(max_examples=100)
@given(calls=st.lists(make_record_strategy(), min_size=1, max_size=10))
def test_format_block_contiene_registros(calls):
    """format_block() contiene el nombre de cada herramienta y su tiempo para cualquier lista de registros."""
    collector = DebugCollector()
    collector.enable()

    for name, args, ms in calls:
        collector.record_call(name, args, ms)

    block = collector.format_block()

    for record in collector.records:
        assert record.tool_name in block
        # El tiempo formateado debe aparecer en el bloque
        assert f"{record.elapsed_ms:.1f} ms" in block


# ---------------------------------------------------------------------------
# Property 6: Bloque vacío cuando no hay herramientas
# Validates: Requirements 2.4, 3.3
# ---------------------------------------------------------------------------

# Feature: debug-mode, Property 6: Bloque vacío cuando no hay herramientas
@settings(max_examples=100)
@given(st.none())
def test_format_block_vacio(_):
    """format_block() con cero registros devuelve un string que indica que no se invocaron herramientas."""
    collector = DebugCollector()
    # No registramos ninguna llamada

    block = collector.format_block()
    assert "(sin herramientas invocadas)" in block
