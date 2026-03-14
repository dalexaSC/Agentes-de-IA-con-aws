# Design Document: Debug Mode

## Overview

El modo debug es una funcionalidad de diagnóstico para el agente AWS que, cuando está activo,
captura y muestra información sobre cada herramienta invocada durante una respuesta: nombre,
argumentos y tiempo de ejecución en milisegundos. Se activa con `debug on` y se desactiva con
`debug off`. El estado es local a la sesión y no se persiste entre ejecuciones.

La implementación se integra en el bucle principal de `agent.py` con mínima intrusión: un nuevo
módulo `debug_collector.py` encapsula toda la lógica de captura, y el bucle existente se extiende
para interceptar los comandos de control y mostrar el bloque de debug tras cada respuesta.

## Architecture

```mermaid
flowchart TD
    U([Usuario]) -->|"debug on / debug off"| CMD{Comando debug?}
    CMD -->|sí| CTRL[Procesar comando\nno enviar al modelo]
    CMD -->|no| RESET[DebugCollector.reset]
    RESET --> AGENT[Agent.__call__]
    AGENT -->|tool_use events| DC[DebugCollector.record_call]
    AGENT --> RESP[Respuesta normal]
    RESP --> HIST[HistoryManager.save_entry\nsolo texto normal]
    RESP --> DISP[Mostrar respuesta]
    DISP -->|debug activo| BLOCK[Mostrar bloque debug]
    DISP -->|debug inactivo| END([Fin])
    BLOCK --> END
```

La intercepción de llamadas a herramientas se realiza mediante el callback `event_handler` que
expone el SDK de Strands. Cada evento de tipo `tool_use` dispara el registro en `DebugCollector`
cuando el modo está activo.

## Components and Interfaces

### DebugCollector (`debug_collector.py`)

Componente central que mantiene el estado del modo debug y registra las llamadas a herramientas.

```python
@dataclass
class ToolCallRecord:
    tool_name: str
    arguments: dict
    elapsed_ms: float

class DebugCollector:
    def __init__(self) -> None: ...
    
    @property
    def enabled(self) -> bool: ...
    
    def enable(self) -> None: ...
    def disable(self) -> None: ...
    def reset(self) -> None:
        """Limpia los registros antes de procesar un nuevo mensaje."""
    
    def record_call(self, tool_name: str, arguments: dict, elapsed_ms: float) -> None:
        """Registra una llamada solo si el modo está activo."""
    
    @property
    def records(self) -> list[ToolCallRecord]: ...
    
    def format_block(self) -> str:
        """Devuelve el bloque de debug formateado para mostrar al usuario."""
```

### Integración en `agent.py`

El bucle principal se modifica en tres puntos:

1. **Detección de comandos**: antes de llamar al agente, verificar si el input es `debug on/off`.
2. **Reset por mensaje**: llamar `collector.reset()` antes de cada invocación al agente.
3. **Mostrar bloque**: tras imprimir la respuesta, mostrar `collector.format_block()` si está activo.

La captura de tiempos se realiza envolviendo la llamada al agente con un event handler que mide
el tiempo entre el inicio de cada tool_use y su finalización.

### Modificaciones al bucle principal

```python
# Pseudocódigo del bucle modificado
collector = DebugCollector()

while True:
    user_input = input("Tú: ").strip()
    
    # Comandos de control
    cmd = user_input.lower()
    if cmd == "debug on":
        # activar, mostrar confirmación, NO guardar en historial
        continue
    if cmd == "debug off":
        # desactivar, mostrar confirmación, NO guardar en historial
        continue
    
    # Procesamiento normal
    collector.reset()
    response = agent(user_input)          # event_handler captura tool_use
    history.save_entry(user_input, str(response))   # solo texto normal
    print(f"\nAgente: {response}\n")
    
    if collector.enabled:
        print(collector.format_block())
```

## Data Models

### ToolCallRecord

```python
@dataclass
class ToolCallRecord:
    tool_name: str       # Nombre de la herramienta, ej: "estimar_costo_lambda"
    arguments: dict      # Argumentos tal como los recibió la herramienta
    elapsed_ms: float    # Duración de la llamada en milisegundos (≥ 0)
```

### Estado de DebugCollector

| Campo | Tipo | Descripción |
|---|---|---|
| `_enabled` | `bool` | Estado actual del modo debug. Inicia en `False`. |
| `_records` | `list[ToolCallRecord]` | Registros de la respuesta actual. Se limpia con `reset()`. |

### Formato del bloque de debug

```
─── 🐛 Debug Info ──────────────────────────────
  [1] estimar_costo_lambda
      args: {"invocaciones": 1000000, "duracion_ms": 200.0, "memoria_mb": 128}
      tiempo: 142.3 ms
─────────────────────────────────────────────────
```

Si no hubo herramientas:
```
─── 🐛 Debug Info ──────────────────────────────
  (sin herramientas invocadas)
─────────────────────────────────────────────────
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Toggle idempotente

*Para cualquier* estado inicial del `DebugCollector`, llamar `enable()` cuando ya está activo no
cambia el estado, y llamar `disable()` cuando ya está inactivo no cambia el estado.

**Validates: Requirements 1.5, 1.6**

---

### Property 2: Reset limpia registros

*Para cualquier* lista de `ToolCallRecord` acumulados en el colector, llamar `reset()` debe
resultar en una lista de registros vacía, independientemente de cuántos registros hubiera antes.

**Validates: Requirements 4.1, 4.2**

---

### Property 3: Record solo cuando activo

*Para cualquier* secuencia de llamadas a `record_call`, si el colector está desactivado, la lista
de registros debe permanecer vacía tras todas las llamadas.

**Validates: Requirements 2.5**

---

### Property 4: Registro completo de llamadas

*Para cualquier* secuencia de N llamadas a herramientas con el colector activo, la lista de
registros debe contener exactamente N entradas, cada una con `tool_name`, `arguments` y
`elapsed_ms ≥ 0`.

**Validates: Requirements 2.1, 2.2, 2.3**

---

### Property 5: Bloque de debug contiene todos los registros

*Para cualquier* lista de registros en el colector, el string devuelto por `format_block()` debe
contener el nombre de cada herramienta registrada y su tiempo de ejecución.

**Validates: Requirements 3.2, 3.4**

---

### Property 6: Bloque vacío cuando no hay herramientas

*Para cualquier* estado del colector con cero registros, `format_block()` debe devolver un string
que indique que no se invocaron herramientas.

**Validates: Requirements 2.4, 3.3**

## Error Handling

| Situación | Comportamiento |
|---|---|
| `record_call` con `elapsed_ms` negativo | Se normaliza a `0.0` |
| `format_block()` con `arguments` no serializable | Se usa `repr()` como fallback |
| Excepción durante la llamada a una herramienta | El colector no registra la llamada (no hay `elapsed_ms` válido); el error lo maneja el SDK de Strands normalmente |
| Comando `debug on/off` con espacios extra | Se aplica `.strip().lower()` antes de comparar |

## Testing Strategy

### Enfoque dual

Se usan dos tipos de pruebas complementarias:

- **Unit tests**: verifican ejemplos concretos, casos borde y condiciones de error.
- **Property-based tests**: verifican propiedades universales sobre rangos amplios de entradas.

### Unit tests (`tests/test_debug_collector.py`)

Cubren:
- Activación/desactivación y mensajes de confirmación
- Que `debug on/off` no se reenvía al modelo ni al historial
- Formato del bloque con 0, 1 y N herramientas
- Que `reset()` limpia los registros entre mensajes

### Property-based tests

Se usa **Hypothesis** (librería estándar de PBT para Python).
Cada test se configura con `@settings(max_examples=100)`.

```python
# Etiqueta de referencia para cada test:
# Feature: debug-mode, Property N: <texto de la propiedad>
```

| Test | Propiedad | Librería |
|---|---|---|
| `test_toggle_idempotente` | Property 1 | Hypothesis |
| `test_reset_limpia_registros` | Property 2 | Hypothesis |
| `test_record_solo_cuando_activo` | Property 3 | Hypothesis |
| `test_registro_completo` | Property 4 | Hypothesis |
| `test_format_block_contiene_registros` | Property 5 | Hypothesis |
| `test_format_block_vacio` | Property 6 | Hypothesis |

Cada property test debe referenciar su propiedad con el tag:
`# Feature: debug-mode, Property N: <texto>`
