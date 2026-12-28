from dataclasses import dataclass

from backend.app.domain.circuit import Circuit

@dataclass(frozen=True)
class TranspilationResult:
    circuit: Circuit
    algorithm: str

    original_gate_count: int
    transpiled_gate_count: int

    original_depth: int
    transpiled_depth: int

    duration_seconds: float

    qubit_mapping: tuple[int, ...] | None = None
    warnings: tuple[str, ...] = ()