from backend.app.domain.circuit import Circuit, Operation, OperationType

PROJECT_FORMAT = "quantum-circuit-project"
PROJECT_VERSION = 1

def circuit_to_dict(circuit: Circuit) -> dict:
    return {
        "format": PROJECT_FORMAT,
        "version": PROJECT_VERSION,
        "circuit": {
            "qubit_count": circuit.qubit_count,
            "classical_bit_count": circuit.classical_bit_count,
            "operations": [
                {
                    "type": operation.type.value,
                    "qubits": list(operation.qubits),
                    "parameters": list(operation.parameters),
                    "classical_bits": list(operation.classical_bits),
                }
                for operation in circuit.operations
            ],
        },
    }

def circuit_from_dict(data: dict) -> Circuit:
    if data["format"] != PROJECT_FORMAT:
        raise ValueError("Unsupported project format.")

    if data["version"] != PROJECT_VERSION:
        raise ValueError("Unsupported project version.")

    circuit_data = data["circuit"]

    operations = tuple(
        Operation(
            type=OperationType(operation["type"]),
            qubits=tuple(operation["qubits"]),
            parameters=tuple(operation.get("parameters", [])),
            classical_bits=tuple(operation.get("classical_bits", [])),
        )
        for operation in circuit_data["operations"]
    )

    return Circuit(
        qubit_count=circuit_data["qubit_count"],
        classical_bit_count=circuit_data.get("classical_bit_count", 0),
        operations=operations,
    )