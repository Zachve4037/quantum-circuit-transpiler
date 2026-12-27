import pytest

from backend.app.domain.circuit import OperationType
from backend.app.domain.hardware import (
    BackendType,
    HardwareConfiguration,
)


def create_test_hardware():
    return HardwareConfiguration(
        id="test-device",
        name="Test Quantum Device",
        qubit_count=3,
        native_gates=frozenset({
            OperationType.H,
            OperationType.X,
            OperationType.RZ,
            OperationType.CX,
        }),
        connectivity=frozenset({
            (0, 1),
            (1, 2),
        }),
        backend_type=BackendType.QUANTUM_HARDWARE,
    )


def test_create_hardware_configuration():
    hardware = create_test_hardware()

    assert hardware.id == "test-device"
    assert hardware.qubit_count == 3
    assert OperationType.H in hardware.native_gates
    assert hardware.backend_type == BackendType.QUANTUM_HARDWARE


def test_hardware_rejects_zero_qubits():
    with pytest.raises(ValueError):
        HardwareConfiguration(
            id="invalid",
            name="Invalid device",
            qubit_count=0,
            native_gates=frozenset(),
        )


def test_hardware_rejects_invalid_native_gate():
    with pytest.raises(ValueError):
        HardwareConfiguration(
            id="invalid",
            name="Invalid device",
            qubit_count=2,
            native_gates=frozenset({
                OperationType.MEASURE,
            }),
        )


def test_hardware_rejects_nonexistent_connected_qubit():
    with pytest.raises(ValueError):
        HardwareConfiguration(
            id="invalid",
            name="Invalid device",
            qubit_count=2,
            native_gates=frozenset(),
            connectivity=frozenset({
                (0, 2),
            }),
        )


def test_hardware_rejects_self_connection():
    with pytest.raises(ValueError):
        HardwareConfiguration(
            id="invalid",
            name="Invalid device",
            qubit_count=2,
            native_gates=frozenset(),
            connectivity=frozenset({
                (0, 0),
            }),
        )


def test_connectivity_is_undirected():
    hardware = HardwareConfiguration(
        id="test",
        name="Test",
        qubit_count=2,
        native_gates=frozenset({OperationType.CX}),
        connectivity=frozenset({
            (1, 0),
        }),
    )

    assert hardware.connectivity == frozenset({
        (0, 1),
    })


def test_hardware_rejects_measurement_as_native_gate():
    with pytest.raises(ValueError):
        HardwareConfiguration(
            id="invalid",
            name="Invalid device",
            qubit_count=2,
            native_gates=frozenset({
                OperationType.MEASURE,
            }),
        )


def test_hardware_default_values():
    hardware = HardwareConfiguration(
        id="simulator",
        name="Local Simulator",
        qubit_count=5,
        native_gates=frozenset({OperationType.H}),
    )

    assert hardware.supports_measurement is True
    assert hardware.supports_reset is False
    assert hardware.connectivity == frozenset()
    assert hardware.backend_type == BackendType.LOCAL_SIMULATOR