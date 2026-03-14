"""
Módulo de captura de información de debug para el agente AWS.
Registra las llamadas a herramientas cuando el modo debug está activo.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass
class ToolCallRecord:
    tool_name: str
    arguments: dict
    elapsed_ms: float


class DebugCollector:
    def __init__(self) -> None:
        self._enabled: bool = False
        self._records: list[ToolCallRecord] = []

    @property
    def enabled(self) -> bool:
        return self._enabled

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    def reset(self) -> None:
        """Limpia los registros antes de procesar un nuevo mensaje."""
        self._records = []

    def record_call(self, tool_name: str, arguments: dict, elapsed_ms: float) -> None:
        """Registra una llamada solo si el modo está activo."""
        if not self._enabled:
            return
        normalized_ms = max(0.0, elapsed_ms)
        self._records.append(ToolCallRecord(
            tool_name=tool_name,
            arguments=arguments,
            elapsed_ms=normalized_ms,
        ))

    @property
    def records(self) -> list[ToolCallRecord]:
        return list(self._records)

    def format_block(self) -> str:
        """Devuelve el bloque de debug formateado para mostrar al usuario."""
        header = "─── 🐛 Debug Info ──────────────────────────────"
        footer = "─────────────────────────────────────────────────"
        lines = [header]

        if not self._records:
            lines.append("  (sin herramientas invocadas)")
        else:
            for i, record in enumerate(self._records, start=1):
                try:
                    args_str = json.dumps(record.arguments, ensure_ascii=False)
                except (TypeError, ValueError):
                    args_str = repr(record.arguments)
                lines.append(f"  [{i}] {record.tool_name}")
                lines.append(f"      args: {args_str}")
                lines.append(f"      tiempo: {record.elapsed_ms:.1f} ms")

        lines.append(footer)
        return "\n".join(lines)
