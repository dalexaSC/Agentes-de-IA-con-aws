# Design Document: Conversation History

## Overview

Esta feature agrega persistencia del historial de conversación al agente AWS (`mi-agente-aws/agent.py`). El componente `History_Manager` se encarga de cargar, guardar y resumir las interacciones entre el usuario y el agente. El historial se persiste en `mi-agente-aws/historial.json` como un array JSON con codificación UTF-8.

El agente usa el framework [Strands](https://strandsagents.com/) con Amazon Bedrock Nova Pro. La integración es mínima: se añade un módulo `history_manager.py` y se modifica el bloque `__main__` de `agent.py` para invocar las operaciones de carga y guardado en los momentos correctos.

## Architecture

```mermaid
flowchart TD
    A[agent.py __main__] -->|startup| B[HistoryManager.load]
    B -->|file exists| C[Parse JSON]
    B -->|file missing| D[Empty list]
    C -->|valid| E[Show summary]
    C -->|invalid JSON| F[Warn + empty list]
    A -->|per turn| G[agent(user_input)]
    G --> H[HistoryManager.save_entry]
    H --> I[Append to memory]
    I --> J[Write historial.json]
    J -->|write error| K[Warn, continue]
```

El flujo es estrictamente secuencial dentro del loop principal. No hay concurrencia ni hilos adicionales; el guardado ocurre de forma síncrona después de cada respuesta del agente.

## Components and Interfaces

### `history_manager.py` (nuevo módulo)

```python
class HistoryManager:
    def __init__(self, filepath: str): ...
    def load(self) -> None: ...
    def save_entry(self, pregunta: str, respuesta: str) -> None: ...
    def _write(self) -> None: ...  # privado
    @property
    def entries(self) -> list[dict]: ...
```

- `load()`: lee `historial.json`, inicializa `self._entries` y muestra el resumen o advertencia por consola.
- `save_entry(pregunta, respuesta)`: crea una `Conversation_Entry`, la agrega a `self._entries` y llama a `_write()`.
- `_write()`: serializa `self._entries` a JSON (indent=2, ensure_ascii=False) y escribe el archivo. Captura excepciones de I/O y muestra advertencia sin relanzar.

### Modificaciones en `agent.py`

```python
from history_manager import HistoryManager

history = HistoryManager("historial.json")

if __name__ == "__main__":
    history.load()                          # Req 1, Req 4.1
    print("Agente AWS listo. Escribe 'salir' para terminar.\n")
    while True:
        user_input = input("Tú: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("salir", "exit", "quit"):
            print("¡Hasta luego!")
            break
        response = agent(user_input)
        history.save_entry(user_input, str(response))  # Req 2, Req 4.2
        print(f"\nAgente: {response}\n")
```

## Data Models

### `Conversation_Entry`

```json
{
  "timestamp": "2024-01-15T10:30:00.123456",
  "pregunta": "¿Cuánto cuesta Lambda con 1M invocaciones?",
  "respuesta": "El costo estimado es..."
}
```

| Campo | Tipo | Descripción |
|---|---|---|
| `timestamp` | `str` ISO 8601 | Momento en que se generó la respuesta (`datetime.now().isoformat()`) |
| `pregunta` | `str` | Texto exacto ingresado por el usuario |
| `respuesta` | `str` | Texto de la respuesta del agente |

### `History_File` (`historial.json`)

Array JSON de cero o más `Conversation_Entry` objects:

```json
[
  {
    "timestamp": "2024-01-15T10:30:00.123456",
    "pregunta": "¿Qué es S3?",
    "respuesta": "Amazon S3 es un servicio de almacenamiento..."
  }
]
```

- Codificación: UTF-8
- Indentación: 2 espacios
- Ubicación: `mi-agente-aws/historial.json`


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Archivo inexistente produce lista vacía sin error

*For any* ruta de archivo que no exista en el sistema de archivos, llamar a `HistoryManager.load()` debe resultar en `entries == []` sin lanzar ninguna excepción.

**Validates: Requirements 1.2**

---

### Property 2: JSON inválido produce lista vacía sin error

*For any* archivo cuyo contenido no sea JSON válido (strings arbitrarios, binarios, JSON truncado), llamar a `HistoryManager.load()` debe resultar en `entries == []` sin lanzar ninguna excepción.

**Validates: Requirements 1.3**

---

### Property 3: Resumen correcto al cargar historial no vacío

*For any* lista no vacía de `Conversation_Entry` objects válidos escritos en el archivo, al llamar a `load()` el texto impreso en consola debe contener el número total de entradas y las fechas de la primera y última entrada. Para lista vacía, debe indicar que no hay conversaciones previas.

**Validates: Requirements 1.4, 1.5**

---

### Property 4: save_entry crea entrada con estructura y timestamp correctos

*For any* par de strings `(pregunta, respuesta)`, llamar a `save_entry(pregunta, respuesta)` debe agregar al historial en memoria exactamente un objeto con los campos `timestamp`, `pregunta` y `respuesta`, donde `timestamp` es parseable como ISO 8601 con `datetime.fromisoformat()`.

**Validates: Requirements 2.1, 3.2**

---

### Property 5: save_entry persiste y preserva entradas previas (round-trip insert)

*For any* historial con N entradas existentes, llamar a `save_entry()` debe resultar en que: (a) el historial en memoria tiene N+1 entradas, (b) las N entradas originales están intactas, (c) el archivo `historial.json` contiene exactamente las N+1 entradas al leerlo de nuevo.

**Validates: Requirements 2.2, 2.5, 3.1**

---

### Property 6: Formato JSON del archivo es UTF-8 con indentación de 2 espacios

*For any* lista de entradas guardada, el contenido del archivo debe ser decodificable como UTF-8, parseable como JSON array, y cada línea de indentación de campos debe usar exactamente 2 espacios.

**Validates: Requirements 2.3, 3.3**

---

### Property 7: Round-trip de serialización es idempotente

*For any* lista de `Conversation_Entry` objects, serializar a JSON y luego deserializar debe producir una estructura equivalente a la original (mismos campos, mismos valores). Aplicar el ciclo dos veces debe producir el mismo resultado que aplicarlo una vez.

**Validates: Requirements 3.4**

---

## Error Handling

| Situación | Comportamiento |
|---|---|
| `historial.json` no existe | `load()` inicializa `entries = []`, sin error |
| `historial.json` contiene JSON inválido | `load()` inicializa `entries = []`, imprime advertencia |
| Error de escritura en `_write()` | Captura `OSError`/`IOError`, imprime advertencia, no relanza |
| `pregunta` o `respuesta` vacías | Se guarda igual; la validación de input es responsabilidad del loop principal |

Todos los errores de I/O se capturan con `try/except` y se reportan por `print()` a stderr o stdout. El agente nunca termina abruptamente por un fallo del `HistoryManager`.

## Testing Strategy

### Enfoque dual: unit tests + property-based tests

**Unit tests** (pytest) cubren:
- Ejemplo concreto de carga exitosa con entradas reales
- Ejemplo de error de escritura (mock de `open` que lanza `OSError`)
- Integración: flujo completo de una sesión con 2-3 turnos
- Edge case: lista vacía al cargar

**Property-based tests** (Hypothesis) cubren las 7 propiedades del diseño. Cada test debe ejecutar mínimo 100 iteraciones (configuración por defecto de Hypothesis).

### Configuración de Hypothesis

```python
from hypothesis import given, settings, strategies as st

@settings(max_examples=100)
@given(st.text(min_size=1), st.text(min_size=1))
def test_save_entry_structure(pregunta, respuesta):
    # Feature: conversation-history, Property 4: save_entry crea entrada con estructura y timestamp correctos
    ...
```

Cada test de propiedad debe incluir un comentario con el tag:
`# Feature: conversation-history, Property N: <texto de la propiedad>`

### Generadores necesarios

- `st.text()` — para preguntas y respuestas arbitrarias (incluye caracteres en español, emojis, etc.)
- `st.lists(conversation_entry_strategy(), min_size=0)` — para historiales de tamaño variable
- `st.binary()` y `st.text()` — para contenido inválido de archivo (Property 2)
- `st.integers(min_value=0, max_value=50)` — para tamaño de historial previo (Property 5)

### Estructura de archivos de test

```
mi-agente-aws/
  tests/
    test_history_manager.py       # unit tests
    test_history_manager_pbt.py   # property-based tests (Hypothesis)
```

### Dependencias de test

```
pytest
hypothesis
```
