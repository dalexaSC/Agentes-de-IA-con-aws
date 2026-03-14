# Plan de Implementación: Conversation History

## Overview

Agregar persistencia del historial de conversación al agente AWS. Se crea el módulo `history_manager.py` y se modifica `agent.py` para integrar la carga y el guardado de cada interacción.

## Tasks

- [x] 1. Crear el módulo `history_manager.py`
  - Crear `mi-agente-aws/history_manager.py` con la clase `HistoryManager`
  - Implementar `__init__(self, filepath: str)` que inicializa `self._filepath` y `self._entries = []`
  - Implementar la propiedad `entries` que retorna `self._entries`
  - _Requirements: 1.1, 2.1, 3.1_

- [ ] 2. Implementar `HistoryManager.load()`
  - [x] 2.1 Implementar lógica de carga del archivo
    - Si el archivo no existe, dejar `self._entries = []` sin lanzar excepción
    - Si el archivo existe pero contiene JSON inválido, dejar `self._entries = []` y mostrar advertencia por consola
    - Si el archivo es válido, parsear el array JSON y asignarlo a `self._entries`
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 2.2 Implementar el resumen al cargar
    - Si `self._entries` tiene al menos una entrada, imprimir número total, fecha de primera y última entrada
    - Si `self._entries` está vacío, imprimir mensaje indicando que no hay conversaciones previas
    - _Requirements: 1.4, 1.5_

  - [ ]* 2.3 Escribir property test para `load()` con archivo inexistente (Property 1)
    - **Property 1: Archivo inexistente produce lista vacía sin error**
    - **Validates: Requirements 1.2**

  - [ ]* 2.4 Escribir property test para `load()` con JSON inválido (Property 2)
    - **Property 2: JSON inválido produce lista vacía sin error**
    - **Validates: Requirements 1.3**

  - [ ]* 2.5 Escribir property test para el resumen de `load()` (Property 3)
    - **Property 3: Resumen correcto al cargar historial no vacío**
    - **Validates: Requirements 1.4, 1.5**

- [ ] 3. Implementar `HistoryManager.save_entry()` y `_write()`
  - [x] 3.1 Implementar `_write()`
    - Serializar `self._entries` con `json.dump(indent=2, ensure_ascii=False)`
    - Escribir el archivo con codificación UTF-8
    - Capturar `OSError`/`IOError` y mostrar advertencia sin relanzar la excepción
    - _Requirements: 2.3, 2.4, 3.3_

  - [x] 3.2 Implementar `save_entry(pregunta, respuesta)`
    - Crear un dict con campos `timestamp` (ISO 8601 via `datetime.now().isoformat()`), `pregunta` y `respuesta`
    - Agregar el dict a `self._entries`
    - Llamar a `self._write()`
    - _Requirements: 2.1, 2.2, 2.5, 3.2_

  - [ ]* 3.3 Escribir property test para estructura de `save_entry()` (Property 4)
    - **Property 4: save_entry crea entrada con estructura y timestamp correctos**
    - **Validates: Requirements 2.1, 3.2**

  - [ ]* 3.4 Escribir property test para persistencia y preservación de entradas (Property 5)
    - **Property 5: save_entry persiste y preserva entradas previas (round-trip insert)**
    - **Validates: Requirements 2.2, 2.5, 3.1**

  - [ ]* 3.5 Escribir property test para formato UTF-8 con indentación (Property 6)
    - **Property 6: Formato JSON del archivo es UTF-8 con indentación de 2 espacios**
    - **Validates: Requirements 2.3, 3.3**

  - [ ]* 3.6 Escribir property test para round-trip de serialización (Property 7)
    - **Property 7: Round-trip de serialización es idempotente**
    - **Validates: Requirements 3.4**

- [ ] 4. Checkpoint — Asegurarse de que todos los tests pasen
  - Asegurarse de que todos los tests pasen, consultar al usuario si surgen dudas.

- [ ] 5. Integrar `HistoryManager` en `agent.py`
  - [ ] 5.1 Agregar import y crear instancia de `HistoryManager` en `agent.py`
    - Importar `HistoryManager` desde `history_manager`
    - Instanciar `history = HistoryManager("historial.json")` antes del bloque `__main__`
    - _Requirements: 4.1_

  - [ ] 5.2 Integrar `history.load()` y `history.save_entry()` en el loop principal
    - Llamar a `history.load()` al inicio del bloque `__main__`, antes del prompt
    - Llamar a `history.save_entry(user_input, str(response))` después de cada respuesta del agente, antes del siguiente prompt
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [ ]* 5.3 Escribir unit tests de integración para el flujo completo
    - Testear una sesión simulada con 2-3 turnos usando mocks del agente
    - Verificar que el archivo `historial.json` contiene todas las entradas al finalizar
    - _Requirements: 4.1, 4.2, 4.4_

- [ ] 6. Configurar estructura de tests y dependencias
  - Crear directorio `mi-agente-aws/tests/` con `__init__.py`
  - Crear `mi-agente-aws/tests/test_history_manager.py` para unit tests con pytest
  - Crear `mi-agente-aws/tests/test_history_manager_pbt.py` para property-based tests con Hypothesis
  - Agregar `pytest` y `hypothesis` a `mi-agente-aws/requirements.txt`
  - _Requirements: 1.1, 2.1, 3.1, 4.1_

- [ ] 7. Checkpoint final — Asegurarse de que todos los tests pasen
  - Asegurarse de que todos los tests pasen, consultar al usuario si surgen dudas.

## Notes

- Las tareas marcadas con `*` son opcionales y pueden omitirse para un MVP más rápido
- Cada tarea referencia requisitos específicos para trazabilidad
- Los property tests usan Hypothesis con mínimo 100 ejemplos por defecto
- Los tests de propiedad deben incluir el comentario: `# Feature: conversation-history, Property N: <texto>`
