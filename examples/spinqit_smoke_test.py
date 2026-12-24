from spinqit import (
    Circuit,
    H,
    CX,
    get_compiler,
    get_basic_simulator,
    BasicSimulatorConfig,
)


def main():
    # 1. Create a quantum circuit with two qubits
    circuit = Circuit()
    qubits = circuit.allocateQubits(2)

    # 2. Build a Bell state
    circuit << (H, qubits[0])
    circuit << (CX, (qubits[0], qubits[1]))

    # 3. Compile the circuit
    compiler = get_compiler("native")
    executable = compiler.compile(circuit, 0)

    # 4. Configure the local simulator
    simulator = get_basic_simulator()
    config = BasicSimulatorConfig()
    config.configure_shots(1024)

    # 5. Execute the circuit
    result = simulator.execute(executable, config)

    print("Measurement counts:")
    print(result.counts)


if __name__ == "__main__":
    main()
