import json
from pathlib import Path

from backend.app.domain.circuit import Circuit
from backend.app.infrastructure.file_storage.circuit_json import (
    circuit_to_dict,
    circuit_from_dict,
)


def save_circuit(circuit: Circuit, path: str | Path) -> None:
    file_path = Path(path)

    file_path.parent.mkdir(parents=True, exist_ok=True)

    data = circuit_to_dict(circuit)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_circuit(path: str | Path) -> Circuit:
    file_path = Path(path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return circuit_from_dict(data)