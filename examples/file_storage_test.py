from backend.app.domain.circuit import (
    Circuit,
    Operation,
    OperationType,
)

from backend.app.infrastructure.file_storage.circuit_file_storage import (
    save_circuit,
    load_circuit,
)
def main():
    circuit = Circuit(
        qubit_count=2,
        classical_bit_count=2,
        operations=(
            Operation(OperationType.H, (0,)),
            Operation(OperationType.CX, (0, 1)),
        ),
    )

    save_circuit(circuit, "example-files/bell_circuit.json")

    loaded = load_circuit("example-files/bell_circuit.json")

    print("Original:", circuit)
    print("Loaded:", loaded)
    print("Identical:", circuit == loaded)


if __name__ == "__main__":
    main()