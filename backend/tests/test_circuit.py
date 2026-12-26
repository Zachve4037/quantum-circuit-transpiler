import pytest

from backend.app.domain.circuit import (
Circuit, Operation, OperationType,
)

def test_create_single_qubit_gate():
    operation = Operation(
        type=OperationType.H,
        qubits=(0,),
    )
    assert operation.type == OperationType.H
    assert operation.qubits == (0,)

def test_create_two_qubit_gate():
    operation = Operation(
        type=OperationType.CX,
        qubits=(0,1),
    )
    assert operation.qubits == (0, 1)

def test_create_rotation_gate():
    operation = Operation(
        type=OperationType.RX,
        qubits=(0,),
        parameters=(1.57,),
    )

    assert operation.parameters == (1.57,)


def test_rotation_gate_requires_parameter():
    with pytest.raises(ValueError):
        Operation(
            type=OperationType.RX,
            qubits=(0,),
        )


def test_single_qubit_gate_rejects_two_qubits():
    with pytest.raises(ValueError):
        Operation(
            type=OperationType.H,
            qubits=(0, 1),
        )


def test_two_qubit_gate_requires_two_qubits():
    with pytest.raises(ValueError):
        Operation(
            type=OperationType.CX,
            qubits=(0,),
        )


def test_measurement_requires_classical_bit():
    with pytest.raises(ValueError):
        Operation(
            type=OperationType.MEASURE,
            qubits=(0,),
        )


def test_create_valid_circuit():
    circuit = Circuit(
        qubit_count=2,
        classical_bit_count=2,
        operations=(
            Operation(OperationType.H, (0,)),
            Operation(OperationType.CX, (0, 1)),
            Operation(
                OperationType.MEASURE,
                (0,),
                classical_bits=(0,),
            ),
            Operation(
                OperationType.MEASURE,
                (1,),
                classical_bits=(1,),
            ),
        ),
    )

    assert circuit.qubit_count == 2
    assert circuit.classical_bit_count == 2
    assert len(circuit.operations) == 4


def test_circuit_rejects_nonexistent_qubit():
    with pytest.raises(ValueError):
        Circuit(
            qubit_count=2,
            operations=(
                Operation(OperationType.H, (2,)),
            ),
        )


def test_circuit_rejects_nonexistent_classical_bit():
    with pytest.raises(ValueError):
        Circuit(
            qubit_count=2,
            classical_bit_count=1,
            operations=(
                Operation(
                    OperationType.MEASURE,
                    (0,),
                    classical_bits=(1,),
                ),
            ),
        )

def test_operation_rejects_non_integer_qubit():
    with pytest.raises(TypeError):
        Operation(OperationType.H, (0.5,))


def test_operation_rejects_boolean_qubit():
    with pytest.raises(TypeError):
        Operation(OperationType.H, (True,))


def test_operation_rejects_invalid_type():
    with pytest.raises(TypeError):
        Operation("H", (0,))


def test_circuit_rejects_non_integer_qubit_count():
    with pytest.raises(TypeError):
        Circuit(qubit_count=2.5)


def test_circuit_rejects_boolean_qubit_count():
    with pytest.raises(TypeError):
        Circuit(qubit_count=True)