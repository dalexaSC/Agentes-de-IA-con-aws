# Mi Agente AWS

Agente conversacional especializado en Amazon Web Services, construido con [Strands Agents](https://strandsagents.com) y Amazon Bedrock (modelo `us.amazon.nova-pro-v1:0`). Responde en español, mantiene historial de conversaciones y ofrece un modo debug para inspeccionar las herramientas invocadas.

## Requisitos previos

- Python 3.10+
- Credenciales de AWS con acceso a Amazon Bedrock en `us-east-1`
- Modelo `us.amazon.nova-pro-v1:0` habilitado en tu cuenta

## Instalación

```bash
cd mi-agente-aws
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

## Configuración

Copia `.env.example` a `.env` y completa tus credenciales de AWS:

```bash
cp .env.example .env
```

```env
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-east-1
```

## Uso

```bash
python agent.py
```

El agente inicia un bucle interactivo. Escribe `salir`, `exit` o `quit` para terminar.

## Herramientas disponibles

### `estimar_costo_lambda`
Calcula el costo mensual estimado de una función AWS Lambda usando los precios estándar de `us-east-1` (solicitudes + cómputo en GB-segundo), descontando el free tier.

**Ejemplos de preguntas:**
- "¿Cuánto me costaría Lambda con 5 millones de invocaciones, 200 ms de duración y 512 MB de memoria?"
- "Estima el costo mensual de una función Lambda que se ejecuta 10 millones de veces con 128 MB y 100 ms promedio."

---

### `recomendar_arquitectura`
Devuelve una arquitectura AWS recomendada con servicios, descripción y buenas prácticas para un caso de uso dado.

Casos de uso soportados: `api_rest`, `streaming`, `ml_inference`, `static_web`, `batch`.

**Ejemplos de preguntas:**
- "¿Qué arquitectura AWS me recomiendas para construir una API REST serverless?"
- "Necesito procesar datos en tiempo real, ¿qué servicios de AWS uso?"
- "¿Cómo despliego un sitio web estático en AWS?"
- "Dame una arquitectura para inferencia de modelos de machine learning."

---

### `buscar_servicio_aws`
Lista los principales servicios AWS agrupados por categoría con nombre, descripción y caso de uso principal.

Categorías disponibles: `compute`, `storage`, `database`, `ai`, `networking`.

**Ejemplos de preguntas:**
- "¿Qué servicios de cómputo tiene AWS?"
- "Muéstrame los servicios de almacenamiento disponibles en AWS."
- "¿Qué opciones de bases de datos ofrece AWS?"
- "¿Qué servicios de inteligencia artificial tiene AWS?"
- "Explícame los servicios de red de AWS."

---

### `comparar_instancias_ec2`
Compara dos tipos de instancia EC2 por vCPUs, RAM y precio por hora/mes (On-Demand Linux, `us-east-1`).

Familias soportadas: `t3`, `t4g`, `m5`, `c5`, `r5`.

**Ejemplos de preguntas:**
- "¿Cuál es la diferencia entre una t3.micro y una t3.small?"
- "Compara m5.large vs c5.large en precio y rendimiento."
- "¿Vale la pena pagar por una r5.xlarge frente a una m5.xlarge?"

---

### `calculator` *(strands-agents-tools)*
Realiza cálculos matemáticos cuando el agente lo necesita para responder.

**Ejemplos de preguntas:**
- "Si tengo 3 instancias m5.large corriendo 24/7, ¿cuánto pago al mes?"

---

### `current_time` *(strands-agents-tools)*
Obtiene la fecha y hora actual.

**Ejemplos de preguntas:**
- "¿Qué hora es ahora?"

---

## Modo Debug

El modo debug muestra un bloque de diagnóstico tras cada respuesta con las herramientas invocadas, sus argumentos y el tiempo de ejecución.

```
debug on    # activa el modo debug
debug off   # desactiva el modo debug
```

Ejemplo de salida con debug activo:

```
─── 🐛 Debug Info ──────────────────────────────
  [1] estimar_costo_lambda
      args: {"invocaciones": 5000000, "duracion_ms": 200.0, "memoria_mb": 512}
      tiempo: 342.7 ms
─────────────────────────────────────────────────
```

Los comandos `debug on` / `debug off` no se envían al modelo ni se guardan en el historial.

## Historial de conversaciones

Las conversaciones se persisten automáticamente en `historial.json`. Al iniciar el agente se carga el historial previo y se muestra un resumen con la primera y última conversación registrada.

## Estructura del proyecto

```
mi-agente-aws/
├── agent.py            # Bucle principal del agente
├── tools.py            # Herramientas personalizadas de AWS
├── debug_collector.py  # Módulo de captura de debug
├── history_manager.py  # Persistencia del historial
├── historial.json      # Historial de conversaciones (generado automáticamente)
├── requirements.txt    # Dependencias
└── .env.example        # Plantilla de variables de entorno
```

## Tests

```bash
# Todos los tests
pytest tests/ -v

# Solo tests del módulo debug
pytest tests/test_debug_collector.py -v
```
