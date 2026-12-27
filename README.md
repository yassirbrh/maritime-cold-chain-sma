# Maritime Cold Chain Energy Management

**Author:** Yassir BRHAIBERH  
**Module:** Multi-Agent Systems — Master MSID  
**Subject:** 18 — Maritime Cold Chain

## Objective

Optimize electrical power allocation among refrigerated
containers while respecting generator capacity and
cargo-specific thermal constraints.

## Architecture

- ReeferAgent: local utility maximization
- GeneratorAgent: available power monitoring
- ShipEnergyAgent: energy coordination
- CargoKBAgent: cargo knowledge management

## Technologies

Python, Mosquitto, Paho-MQTT, RDFLib, SciPy,
NumPy, Pandas and Matplotlib.

## Installation

Create a Python virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install --no-cache-dir -r requirements.txt

A running Mosquitto broker is required on localhost:1883.

## Execution

Integration test:

    python main.py

Complete experiments:

    python run_experiments.py --steps 12

Generate figures:

    python analyze_results.py

## Experimental Strategies

- S1: Uncoordinated allocation
- S2: Generalized Nash equilibrium
- S3: Distributed price-based coordination
- S4: Centralized social optimum

## Results

Experimental datasets and scientific figures are
available in the results directory.

## Limitations

The thermal parameters are illustrative.
Communication loss is simulated at the application level.
The model has not been validated on a real vessel.
