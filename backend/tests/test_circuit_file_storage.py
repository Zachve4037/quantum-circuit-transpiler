import pytest

from backend.app.domain.circuit import (
    Circuit,
    Operation,
    OperationType,
)

from backend.app.infrastructure.file_storage.circuit_file_storage import (
    save_circuit,
    load_circuit,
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


def test_save_circuit_creates_file(tmp_path):
    circuit = create_bell_circuit()
    file_path = tmp_path / "bell_circuit.json"

    save_circuit(circuit, file_path)

    assert file_path.exists()


def test_load_circuit_restores_saved_circuit(tmp_path):
    original = create_bell_circuit()
    file_path = tmp_path / "bell_circuit.json"

    save_circuit(original, file_path)
    restored = load_circuit(file_path)

    assert restored == original


def test_save_circuit_creates_missing_directories(tmp_path):
    circuit = create_bell_circuit()
    file_path = tmp_path / "projects" / "quantum" / "bell.json"

    save_circuit(circuit, file_path)

    assert file_path.exists()
    assert load_circuit(file_path) == circuit


def test_load_circuit_rejects_missing_file(tmp_path):
    file_path = tmp_path / "does_not_exist.json"

    with pytest.raises(FileNotFoundError):
        load_circuit(file_path)