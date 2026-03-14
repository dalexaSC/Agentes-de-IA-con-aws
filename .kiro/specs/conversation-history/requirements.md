# Requirements Document

## Introduction

Esta feature agrega persistencia del historial de conversación al agente AWS construido con el framework Strands en Python. Cada interacción entre el usuario y el agente se guarda en un archivo `historial.json` ubicado en el directorio `mi-agente-aws/`. Al iniciar el agente, el historial existente se carga y se muestra un resumen al usuario.

## Glossary

- **History_Manager**: Componente responsable de cargar, guardar y resumir el historial de conversación.
- **Conversation_Entry**: Registro individual de una interacción, compuesto por timestamp, pregunta del usuario y respuesta del agente.
- **History_File**: Archivo `historial.json` ubicado en `mi-agente-aws/` que persiste el historial de conversación.
- **Agent**: El agente AWS definido en `mi-agente-aws/agent.py` usando el framework Strands con Amazon Bedrock Nova Pro.
- **Session**: Una ejecución del agente desde que inicia hasta que el usuario escribe `salir`, `exit` o `quit`.

## Requirements

### Requirement 1: Carga del historial al iniciar

**User Story:** Como usuario del agente AWS, quiero que el agente cargue el historial de conversaciones previas al iniciar, para que pueda ver un resumen de mis interacciones anteriores.

#### Acceptance Criteria

1. WHEN el Agent inicia, THE History_Manager SHALL intentar cargar el History_File desde `mi-agente-aws/historial.json`.
2. IF el History_File no existe al iniciar, THEN THE History_Manager SHALL inicializar el historial como una lista vacía sin producir un error.
3. IF el History_File existe pero contiene JSON inválido, THEN THE History_Manager SHALL inicializar el historial como una lista vacía y mostrar un mensaje de advertencia al usuario.
4. WHEN el History_File es cargado exitosamente y contiene al menos una Conversation_Entry, THE History_Manager SHALL mostrar un resumen con el número total de conversaciones previas y la fecha de la primera y última entrada.
5. WHEN el History_File es cargado exitosamente y no contiene ninguna Conversation_Entry, THE History_Manager SHALL mostrar un mensaje indicando que no hay conversaciones previas.

### Requirement 2: Guardado de cada interacción

**User Story:** Como usuario del agente AWS, quiero que cada pregunta y respuesta se guarde automáticamente, para que el historial esté siempre actualizado.

#### Acceptance Criteria

1. WHEN el Agent produce una respuesta a una entrada del usuario, THE History_Manager SHALL crear una Conversation_Entry con los campos: `timestamp` (ISO 8601), `pregunta` (texto del usuario) y `respuesta` (texto del agente).
2. WHEN una Conversation_Entry es creada, THE History_Manager SHALL agregarla al historial en memoria y persistirla en el History_File de forma inmediata.
3. THE History_Manager SHALL serializar el historial completo como un array JSON con codificación UTF-8 y formato legible (indentación de 2 espacios).
4. IF ocurre un error al escribir el History_File, THEN THE History_Manager SHALL mostrar un mensaje de advertencia al usuario sin interrumpir la ejecución del Agent.
5. THE History_Manager SHALL preservar todas las Conversation_Entry previas al agregar una nueva entrada, sin sobrescribir el historial existente.

### Requirement 3: Formato del archivo historial.json

**User Story:** Como desarrollador, quiero que el archivo historial.json tenga un formato consistente y legible, para que pueda inspeccionarlo o procesarlo externamente.

#### Acceptance Criteria

1. THE History_File SHALL contener un array JSON donde cada elemento es un objeto con exactamente los campos `timestamp`, `pregunta` y `respuesta`.
2. THE History_Manager SHALL escribir el campo `timestamp` en formato ISO 8601 (ejemplo: `"2024-01-15T10:30:00.123456"`).
3. THE History_Manager SHALL escribir el History_File con indentación de 2 espacios y codificación UTF-8 para garantizar legibilidad y soporte de caracteres en español.
4. FOR ALL Conversation_Entry objects written to the History_File, reading and re-writing the History_File SHALL produce an equivalent JSON structure (round-trip property).

### Requirement 4: Integración con el loop principal del agente

**User Story:** Como usuario del agente AWS, quiero que el guardado del historial sea transparente durante la conversación, para que no interrumpa mi flujo de trabajo.

#### Acceptance Criteria

1. WHEN el Agent inicia en el bloque `__main__`, THE History_Manager SHALL ejecutar la carga del historial antes de presentar el prompt de entrada al usuario.
2. WHEN el usuario ingresa una pregunta y el Agent genera una respuesta, THE History_Manager SHALL guardar la Conversation_Entry antes de mostrar el siguiente prompt de entrada.
3. WHILE el Agent está procesando una respuesta, THE History_Manager SHALL no bloquear ni modificar el historial en memoria.
4. WHEN el usuario termina la Session con `salir`, `exit` o `quit`, THE History_Manager SHALL garantizar que la última Conversation_Entry haya sido persistida en el History_File antes de que el proceso termine.
