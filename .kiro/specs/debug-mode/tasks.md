# Plan de Implementación: Debug Mode

## Overview

Implementar el modo debug para el agente AWS en Python. Se crea un módulo `debug_collector.py`
con la clase `DebugCollector` y se modifica el bucle principal de `agent.py` para interceptar
los comandos `debug on/off`, capturar eventos de herramientas y mostrar el bloque de diagnóstico.

## Tasks

- [x] 1. Crear el módulo DebugCollector
  - Crear `mi-agente-aws/debug_collector.py` con el dataclass `ToolCallRecord` y la clase `DebugCollector`
  - Implementar `enable()`, `disable()`, `reset()`, `record_call()`, `records` y `format_block()`
  - `record_call` debe ignorar llamadas cuando `_enabled` es `False` y normalizar `elapsed_ms < 0` a `0.0`
  - `format_block()` debe usar `repr()` como fallback si `arguments` no es serializable a JSON
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.2, 3.3, 3.4, 4.1, 4.2_

  - [ ]* 1.1 Escribir property test: Toggle idempotente
    - **Property 1: Toggle idempotente**
    - Verificar que `enable()` cuando ya está activo no cambia el estado, y `disable()` cuando ya está inactivo tampoco
    - Usar `@given(st.booleans())` para el estado inicial
    - **Validates: Requirements 1.5, 1.6**

  - [ ]* 1.2 Escribir property test: Reset limpia registros
    - **Property 2: Reset limpia registros**
    - Verificar que `reset()` deja `records` vacío para cualquier cantidad de registros previos
    - Usar `@given(st.lists(...))` con listas de registros generados
    - **Validates: Requirements 4.1, 4.2**

  - [ ]* 1.3 Escribir property test: Record solo cuando activo
    - **Property 3: Record solo cuando activo**
    - Verificar que con el colector desactivado, `records` permanece vacío tras cualquier secuencia de `record_call`
    - **Validates: Requirements 2.5**

  - [ ]* 1.4 Escribir property test: Registro completo de llamadas
    - **Property 4: Registro completo de llamadas**
    - Verificar que N llamadas con el colector activo producen exactamente N registros, cada uno con `tool_name`, `arguments` y `elapsed_ms >= 0`
    - **Validates: Requirements 2.1, 2.2, 2.3**

  - [ ]* 1.5 Escribir property test: Bloque de debug contiene todos los registros
    - **Property 5: Bloque de debug contiene todos los registros**
    - Verificar que `format_block()` contiene el nombre de cada herramienta y su tiempo para cualquier lista de registros
    - **Validates: Requirements 3.2, 3.4**

  - [ ]* 1.6 Escribir property test: Bloque vacío cuando no hay herramientas
    - **Property 6: Bloque vacío cuando no hay herramientas**
    - Verificar que `format_block()` con cero registros devuelve un string que indica que no se invocaron herramientas
    - **Validates: Requirements 2.4, 3.3**

- [x] 2. Checkpoint — Asegurar que todos los tests del módulo pasan
  - Ejecutar `pytest mi-agente-aws/tests/test_debug_collector.py -v`
  - Asegurar que todos los tests pasan, preguntar al usuario si surgen dudas.

- [x] 3. Integrar DebugCollector en el bucle principal de agent.py
  - Importar `DebugCollector` en `agent.py`
  - Instanciar `collector = DebugCollector()` antes del bucle
  - Detectar `debug on` / `debug off` (case-insensitive, con `.strip().lower()`) antes de llamar al agente
  - Mostrar confirmación en español; si ya está en el estado solicitado, mostrar mensaje indicándolo
  - NO reenviar los comandos al modelo ni guardarlos en `history`
  - Llamar `collector.reset()` al inicio de cada mensaje normal
  - Conectar el `event_handler` del SDK de Strands para capturar eventos `tool_use` y llamar `collector.record_call()`
  - Tras imprimir la respuesta, llamar `print(collector.format_block())` solo si `collector.enabled`
  - Guardar en historial solo el texto normal de la respuesta (sin bloque debug)
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 3.1, 3.5, 4.1, 5.1, 5.2_

  - [ ]* 3.1 Escribir unit tests para la integración de comandos debug en agent.py
    - Verificar que `debug on` activa el modo y muestra confirmación
    - Verificar que `debug off` desactiva el modo y muestra confirmación
    - Verificar que los comandos no se guardan en el historial
    - Verificar que la respuesta normal se guarda en historial sin bloque debug
    - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.2_

- [x] 4. Checkpoint final — Asegurar que todos los tests pasan
  - Ejecutar `pytest mi-agente-aws/tests/ -v`
  - Asegurar que todos los tests pasan, preguntar al usuario si surgen dudas.

## Notes

- Las tareas marcadas con `*` son opcionales y pueden omitirse para un MVP más rápido
- Los property tests usan **Hypothesis** (`pip install hypothesis`)
- Cada property test debe incluir el tag: `# Feature: debug-mode, Property N: <texto>`
- La captura de tiempos se realiza midiendo el tiempo antes y después de cada evento `tool_use` del SDK de Strands
