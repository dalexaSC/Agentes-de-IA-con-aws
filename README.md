# Mi Agente AWS

Agente conversacional especializado en Amazon Web Services, construido con [Strands Agents](https://strandsagents.com) y Amazon Bedrock. Responde en español, mantiene historial de conversaciones y ofrece un modo debug para inspeccionar las herramientas invocadas.

## Estructura del repositorio

```
.
├── mi-agente-aws/      # Código fuente del agente
└── .gitignore
```

## Inicio rápido

```bash
cd mi-agente-aws
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env   # completa tus credenciales AWS
python agent.py
```

Consulta el [README del proyecto](mi-agente-aws/README.md) para documentación completa: herramientas disponibles, modo debug, historial y tests.
