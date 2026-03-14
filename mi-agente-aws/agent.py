import time

from dotenv import load_dotenv
from strands import Agent
from strands.models import BedrockModel
from strands_tools import calculator, current_time
from tools import estimar_costo_lambda, recomendar_arquitectura, buscar_servicio_aws, comparar_instancias_ec2
from history_manager import HistoryManager
from debug_collector import DebugCollector

load_dotenv()

SYSTEM_PROMPT = """Eres un experto en Amazon Web Services (AWS) con más de 10 años de experiencia.
Respondes siempre en español, de forma clara y concisa.
Cuando expliques conceptos técnicos, usas ejemplos prácticos y mencionas buenas prácticas.
Si te preguntan algo fuera del ámbito de AWS o tecnología cloud, rediriges amablemente la conversación.

Tienes acceso a las siguientes capacidades:
- estimar_costo_lambda: calcula el costo mensual estimado de AWS Lambda.
- recomendar_arquitectura: sugiere una arquitectura AWS según el caso de uso (api_rest, streaming, ml_inference, static_web, batch).
- buscar_servicio_aws: lista servicios AWS por categoría (compute, storage, database, ai, networking).
- comparar_instancias_ec2: compara dos tipos de instancia EC2 por vCPUs, RAM y precio por hora.
- calculator: realiza cálculos matemáticos cuando sea necesario.
- current_time: obtiene la fecha y hora actual."""

model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    region_name="us-east-1",
)

agent = Agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=[
        estimar_costo_lambda,
        recomendar_arquitectura,
        buscar_servicio_aws,
        comparar_instancias_ec2,
        calculator,
        current_time,
    ],
)

if __name__ == "__main__":
    history = HistoryManager("historial.json")
    history.load()
    collector = DebugCollector()
    print("Agente AWS listo. Escribe 'salir' para terminar.\n")

    while True:
        user_input = input("Tú: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("salir", "exit", "quit"):
            print("¡Hasta luego!")
            break

        cmd = user_input.strip().lower()

        # Debug control commands — not forwarded to the model or saved to history
        if cmd == "debug on":
            if collector.enabled:
                print("El modo debug ya está activado.")
            else:
                collector.enable()
                print("Modo debug activado.")
            continue

        if cmd == "debug off":
            if not collector.enabled:
                print("El modo debug ya está desactivado.")
            else:
                collector.disable()
                print("Modo debug desactivado.")
            continue

        # Normal message processing
        collector.reset()

        # Build an event_handler that captures tool_use events with timing
        _tool_start: dict = {}

        def event_handler(event: dict) -> None:
            event_type = event.get("event") or event.get("type") or ""
            # Strands SDK emits dicts; tool_use events carry the tool name and input
            if isinstance(event, dict):
                # tool_use start: {"toolUse": {"toolUseId": ..., "name": ..., "input": ...}}
                if "toolUse" in event:
                    tool_info = event["toolUse"]
                    tool_id = tool_info.get("toolUseId", "")
                    _tool_start[tool_id] = (tool_info.get("name", ""), tool_info.get("input", {}), time.monotonic())
                # tool result: {"toolResult": {"toolUseId": ..., ...}}
                elif "toolResult" in event:
                    tool_id = event["toolResult"].get("toolUseId", "")
                    if tool_id in _tool_start:
                        name, arguments, start_t = _tool_start.pop(tool_id)
                        elapsed_ms = (time.monotonic() - start_t) * 1000
                        collector.record_call(name, arguments, elapsed_ms)

        response = agent(user_input, event_handler=event_handler)
        response_text = str(response)

        history.save_entry(user_input, response_text)
        print(f"\nAgente: {response}\n")

        if collector.enabled:
            print(collector.format_block())
