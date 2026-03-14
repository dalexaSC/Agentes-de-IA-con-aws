from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


class HistoryManager:
    """Manages conversation history persistence for the AWS agent."""

    def __init__(self, filepath: str) -> None:
        self._filepath = filepath
        self._entries: list[dict] = []

    @property
    def entries(self) -> list[dict]:
        return self._entries

    def load(self) -> None:
        """Load history from file, initializing to empty list on any error."""
        path = Path(self._filepath)
        if not path.exists():
            self._entries = []
            return
        try:
            content = path.read_text(encoding="utf-8")
            data = json.loads(content)
            if isinstance(data, list):
                self._entries = data
            else:
                print("Advertencia: el historial no tiene el formato esperado. Se inicializa vacío.")
                self._entries = []
        except (json.JSONDecodeError, ValueError):
            print("Advertencia: el archivo de historial contiene JSON inválido. Se inicializa vacío.")
            self._entries = []

        if self._entries:
            first_ts = self._entries[0].get("timestamp", "desconocido")
            last_ts = self._entries[-1].get("timestamp", "desconocido")
            print(
                f"Historial cargado: {len(self._entries)} conversación(es) previa(s). "
                f"Primera: {first_ts} | Última: {last_ts}"
            )
        else:
            print("No hay conversaciones previas.")

    def save_entry(self, pregunta: str, respuesta: str) -> None:
        """Create a Conversation_Entry and persist it immediately."""
        entry: dict = {
            "timestamp": datetime.now().isoformat(),
            "pregunta": pregunta,
            "respuesta": respuesta,
        }
        self._entries.append(entry)
        self._write()

    def _write(self) -> None:
        """Serialize entries to JSON and write to file. Warns on I/O errors."""
        try:
            path = Path(self._filepath)
            path.write_text(
                json.dumps(self._entries, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            print(f"Advertencia: no se pudo guardar el historial: {exc}")
