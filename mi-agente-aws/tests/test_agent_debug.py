"""
Unit tests for debug command integration in agent.py.
Verifies that 'debug on'/'debug off' commands:
  - activate/deactivate the collector and show Spanish confirmation
  - are NOT saved to history
  - normal responses ARE saved to history without the debug block

Run with: pytest tests/test_agent_debug.py -v
"""
import sys
import os
from unittest.mock import MagicMock, patch, call

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from debug_collector import DebugCollector


# ---------------------------------------------------------------------------
# Helpers — simulate the agent.py loop logic in isolation
# ---------------------------------------------------------------------------

def run_loop_iteration(user_input: str, collector: DebugCollector, history, agent_mock=None):
    """
    Reproduces the relevant part of the agent.py main loop for one iteration.
    Returns the printed output as a list of strings.
    """
    printed = []

    cmd = user_input.strip().lower()

    if cmd == "debug on":
        if collector.enabled:
            printed.append("El modo debug ya está activado.")
        else:
            collector.enable()
            printed.append("Modo debug activado.")
        return printed, False  # False = command was handled, not forwarded

    if cmd == "debug off":
        if not collector.enabled:
            printed.append("El modo debug ya está desactivado.")
        else:
            collector.disable()
            printed.append("Modo debug desactivado.")
        return printed, False

    # Normal processing
    collector.reset()
    response_text = str(agent_mock(user_input)) if agent_mock else "respuesta de prueba"
    history.save_entry(user_input, response_text)
    printed.append(f"\nAgente: {response_text}\n")

    if collector.enabled:
        printed.append(collector.format_block())

    return printed, True  # True = forwarded to agent


# ---------------------------------------------------------------------------
# Tests: debug on
# ---------------------------------------------------------------------------

class TestDebugOn:

    def test_debug_on_activa_collector(self):
        collector = DebugCollector()
        history = MagicMock()
        assert not collector.enabled
        run_loop_iteration("debug on", collector, history)
        assert collector.enabled

    def test_debug_on_muestra_confirmacion(self):
        collector = DebugCollector()
        history = MagicMock()
        output, _ = run_loop_iteration("debug on", collector, history)
        assert any("activado" in line.lower() for line in output)

    def test_debug_on_case_insensitive(self):
        collector = DebugCollector()
        history = MagicMock()
        run_loop_iteration("DEBUG ON", collector, history)
        assert collector.enabled

    def test_debug_on_con_espacios(self):
        collector = DebugCollector()
        history = MagicMock()
        run_loop_iteration("  debug on  ", collector, history)
        assert collector.enabled

    def test_debug_on_no_guarda_en_historial(self):
        collector = DebugCollector()
        history = MagicMock()
        run_loop_iteration("debug on", collector, history)
        history.save_entry.assert_not_called()

    def test_debug_on_no_reenvía_al_modelo(self):
        collector = DebugCollector()
        history = MagicMock()
        _, forwarded = run_loop_iteration("debug on", collector, history)
        assert not forwarded

    def test_debug_on_ya_activo_muestra_mensaje(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        output, _ = run_loop_iteration("debug on", collector, history)
        assert any("ya" in line.lower() for line in output)

    def test_debug_on_ya_activo_no_cambia_estado(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        run_loop_iteration("debug on", collector, history)
        assert collector.enabled  # still enabled


# ---------------------------------------------------------------------------
# Tests: debug off
# ---------------------------------------------------------------------------

class TestDebugOff:

    def test_debug_off_desactiva_collector(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        run_loop_iteration("debug off", collector, history)
        assert not collector.enabled

    def test_debug_off_muestra_confirmacion(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        output, _ = run_loop_iteration("debug off", collector, history)
        assert any("desactivado" in line.lower() for line in output)

    def test_debug_off_case_insensitive(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        run_loop_iteration("DEBUG OFF", collector, history)
        assert not collector.enabled

    def test_debug_off_no_guarda_en_historial(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        run_loop_iteration("debug off", collector, history)
        history.save_entry.assert_not_called()

    def test_debug_off_no_reenvía_al_modelo(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        _, forwarded = run_loop_iteration("debug off", collector, history)
        assert not forwarded

    def test_debug_off_ya_inactivo_muestra_mensaje(self):
        collector = DebugCollector()  # starts disabled
        history = MagicMock()
        output, _ = run_loop_iteration("debug off", collector, history)
        assert any("ya" in line.lower() for line in output)

    def test_debug_off_ya_inactivo_no_cambia_estado(self):
        collector = DebugCollector()
        history = MagicMock()
        run_loop_iteration("debug off", collector, history)
        assert not collector.enabled  # still disabled


# ---------------------------------------------------------------------------
# Tests: normal message — history and debug block
# ---------------------------------------------------------------------------

class TestNormalMessage:

    def test_respuesta_normal_se_guarda_en_historial(self):
        collector = DebugCollector()
        history = MagicMock()
        agent_mock = MagicMock(return_value="respuesta de prueba")
        run_loop_iteration("¿Qué es Lambda?", collector, history, agent_mock)
        history.save_entry.assert_called_once()

    def test_historial_guarda_texto_sin_bloque_debug(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        agent_mock = MagicMock(return_value="respuesta de prueba")
        run_loop_iteration("¿Qué es Lambda?", collector, history, agent_mock)
        saved_response = history.save_entry.call_args[0][1]
        assert "🐛" not in saved_response
        assert "Debug Info" not in saved_response

    def test_bloque_debug_se_muestra_cuando_activo(self):
        collector = DebugCollector()
        collector.enable()
        history = MagicMock()
        agent_mock = MagicMock(return_value="respuesta de prueba")
        output, _ = run_loop_iteration("¿Qué es Lambda?", collector, history, agent_mock)
        assert any("Debug Info" in line for line in output)

    def test_bloque_debug_no_se_muestra_cuando_inactivo(self):
        collector = DebugCollector()  # disabled
        history = MagicMock()
        agent_mock = MagicMock(return_value="respuesta de prueba")
        output, _ = run_loop_iteration("¿Qué es Lambda?", collector, history, agent_mock)
        assert not any("Debug Info" in line for line in output)

    def test_mensaje_normal_se_reenvía_al_modelo(self):
        collector = DebugCollector()
        history = MagicMock()
        agent_mock = MagicMock(return_value="respuesta")
        _, forwarded = run_loop_iteration("¿Qué es S3?", collector, history, agent_mock)
        assert forwarded
