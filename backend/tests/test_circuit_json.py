import pytest

from backend.app.domain.circuit import (
Circuit, Operation, OperationType
)

from backend.app.infrastructure.file_storage.circuit_json import (
circuit_from_dict, circuit_to_dict
)

def create_bell_circuit():
    return Circuit(
        qubit_count=2,
        classical_bit_count=2,
        operations=(
            Operation(OperationType.H, (0,)),
            Operation(OperationType.CX, (0, 1)),
            Operation(OperationType.MEASURE, (0,), classical_bits=(0,)),
            Operation(OperationType.MEASURE, (1,), classical_bits=(1,)),
        ),
    )


def test_circuit_to_dict():
    circuit = create_bell_circuit()

    data = circuit_to_dict(circuit)

    assert data["format"] == "quantum-circuit-project"
    assert data["version"] == 1
    assert data["circuit"]["qubit_count"] == 2
    assert data["circuit"]["operations"][0]["type"] == "H"


def test_circuit_from_dict():
    original = create_bell_circuit()

    data = circuit_to_dict(original)
    restored = circuit_from_dict(data)

    assert restored == original


def test_circuit_round_trip_preserves_all_operations():
    original = create_bell_circuit()

    restored = circuit_from_dict(circuit_to_dict(original))

    assert restored.operations == original.operations
    assert restored.qubit_count == original.qubit_count
    assert restored.classical_bit_count == original.classical_bit_count


def test_circuit_from_dict_rejects_unsupported_format():
    data = circuit_to_dict(create_bell_circuit())
    data["format"] = "unknown-format"

    with pytest.raises(ValueError):
        circuit_from_dict(data)


def test_circuit_from_dict_rejects_unsupported_version():
    data = circuit_to_dict(create_bell_circuit())
    data["version"] = 999

    with pytest.raises(ValueError):
        circuit_from_dict(data)