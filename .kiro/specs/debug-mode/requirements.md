# Requirements Document

## Introduction

El modo debug es una funcionalidad del agente AWS que, cuando está activo, muestra información
de diagnóstico adicional junto a la respuesta normal: qué herramientas se invocaron, con qué
argumentos y cuánto tiempo tardó cada llamada. El usuario activa el modo escribiendo `debug on`
y lo desactiva con `debug off`. El estado persiste durante toda la sesión pero no entre sesiones.

## Glossary

- **Agent**: El agente conversacional de AWS definido en `agent.py` que procesa mensajes del usuario.
- **Debug_Mode**: Estado booleano de la sesión que controla si se muestra información de diagnóstico.
- **Debug_Info**: Conjunto de datos de diagnóstico que incluye nombre de herramienta, argumentos y duración de cada llamada.
- **Tool_Call**: Invocación de una herramienta del agente (e.g. `estimar_costo_lambda`, `buscar_servicio_aws`).
- **Session**: Ejecución continua del agente desde que se inicia hasta que el usuario escribe `salir`.
- **Debug_Collector**: Componente responsable de interceptar y registrar las llamadas a herramientas cuando Debug_Mode está activo.

## Requirements

### Requirement 1: Activación y desactivación del modo debug

**User Story:** As a developer, I want to toggle debug mode on and off during a session, so that I can inspect tool calls without restarting the agent.

#### Acceptance Criteria

1. WHEN the user inputs `debug on` (case-insensitive), THE Agent SHALL activate Debug_Mode and display a confirmation message in Spanish.
2. WHEN the user inputs `debug off` (case-insensitive), THE Agent SHALL deactivate Debug_Mode and display a confirmation message in Spanish.
3. WHEN the user inputs `debug on` or `debug off`, THE Agent SHALL NOT forward the input to the underlying model.
4. THE Agent SHALL initialize Debug_Mode as inactive at session start.
5. WHEN the user inputs `debug on` and Debug_Mode is already active, THE Agent SHALL display a message indicating it is already enabled.
6. WHEN the user inputs `debug off` and Debug_Mode is already inactive, THE Agent SHALL display a message indicating it is already disabled.

---

### Requirement 2: Captura de información de herramientas

**User Story:** As a developer, I want to see which tools were called, with what arguments, and how long each call took, so that I can understand the agent's behavior.

#### Acceptance Criteria

1. WHILE Debug_Mode is active, THE Debug_Collector SHALL record the name of each Tool_Call made during a response.
2. WHILE Debug_Mode is active, THE Debug_Collector SHALL record the arguments passed to each Tool_Call.
3. WHILE Debug_Mode is active, THE Debug_Collector SHALL record the elapsed time in milliseconds for each Tool_Call.
4. WHILE Debug_Mode is active and a response involves zero Tool_Calls, THE Debug_Collector SHALL record an empty list of Tool_Calls.
5. THE Debug_Collector SHALL NOT record any Tool_Call data WHILE Debug_Mode is inactive.

---

### Requirement 3: Presentación de la información de debug

**User Story:** As a developer, I want the debug information to be displayed clearly after each response, so that I can read it without confusion.

#### Acceptance Criteria

1. WHILE Debug_Mode is active, THE Agent SHALL display the normal response text before the Debug_Info block.
2. WHILE Debug_Mode is active, THE Agent SHALL display a Debug_Info block after each response that includes, for each Tool_Call: tool name, arguments, and elapsed time in milliseconds.
3. WHILE Debug_Mode is active and zero Tool_Calls were made, THE Agent SHALL display a message indicating no tools were invoked.
4. THE Agent SHALL format the Debug_Info block in a human-readable way, clearly separating each Tool_Call entry.
5. WHILE Debug_Mode is inactive, THE Agent SHALL NOT display any Debug_Info block.

---

### Requirement 4: Aislamiento entre respuestas

**User Story:** As a developer, I want debug data to be scoped to a single response, so that tool calls from previous messages don't appear in the current debug output.

#### Acceptance Criteria

1. WHEN a new user message is processed, THE Debug_Collector SHALL reset the list of recorded Tool_Calls before processing begins.
2. THE Debug_Collector SHALL only include Tool_Calls from the current response in the Debug_Info block.

---

### Requirement 5: Compatibilidad con el historial de conversación

**User Story:** As a developer, I want debug commands and debug output to be excluded from the conversation history, so that the history only contains meaningful exchanges.

#### Acceptance Criteria

1. WHEN the user inputs `debug on` or `debug off`, THE Agent SHALL NOT save the command to the conversation history via History_Manager.
2. WHILE Debug_Mode is active, THE Agent SHALL save only the user's original question and the normal response text to the conversation history, excluding Debug_Info.
