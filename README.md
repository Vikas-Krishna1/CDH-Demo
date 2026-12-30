# L'Base: Erebus — Command and Data Handling (CDH) Demonstration

**A simulated rover Command and Data Handling architecture demonstrating multi-instrument telemetry collection, validation, processing, and routing.**

This repository contains a software proof of concept for the Command and Data Handling (CDH) architecture developed for the L'Base: Erebus lunar rover mission concept.

The demonstration models an end-to-end data flow between rover instruments, an Onboard Computer (OBC), NASA's Core Flight System (cFS), an NVIDIA Jetson Orin NX processing interface, an F´ telemetry bridge, and a telecommunications interface.

The implementation uses simulated instrument data and prototype software interfaces. It demonstrates the proposed architecture and logical data flow rather than flight-qualified hardware integration.

## System Overview

The CDH demonstration models four instrument data sources:

- LiDAR
- Camera
- Radiation Assessment Detector (RAD)
- Lunar Dust Experiment (LDEX)

The software pipeline demonstrates how instrument data can be collected, validated, processed, packaged, and routed through a unified data-handling architecture.

## Architecture

```text
                    INSTRUMENTS
                         |
          +--------------+--------------+
          |              |              |
         LiDAR         Camera          RAD / LDEX
          |              |              |
          +--------------+--------------+
                         |
                         v
                 Onboard Computer
                        (OBC)
                         |
                         v
                  Core Flight System
                       (cFS)
                         |
             +-----------+-----------+
             |                       |
             v                       v
       AI Processing            Science Data
       Jetson Interface          Processing
             |                       |
             +-----------+-----------+
                         |
                         v
                  F´ Telemetry Bridge
                         |
                         v
                Telecommunications
                     Interface
```

## Instrument Pipelines

### 1. LiDAR Processing

The simulated LiDAR pipeline demonstrates:

- Range telemetry generation.
- OBC and cFS routing.
- Range conversion and validation.
- Point representation.
- Minimum, maximum, and average distance calculations.
- Basic obstacle detection.
- Navigation status generation.
- Telemetry packaging.

The current obstacle-detection logic uses basic geometric analysis as a placeholder for more advanced terrain-processing methods.

### 2. Camera Processing

The camera pipeline demonstrates:

- Camera initialization.
- Simulated frame acquisition.
- Frame metadata generation.
- Frame validation.
- Image integrity hashing.
- OBC and cFS routing.
- Processing through the AI interface.

The current implementation analyzes frame metadata, including resolution, channel count, pixel count, and validity.

### 3. RAD Science Data

The RAD pipeline simulates radiation measurements, including:

- Particle counts.
- Radiation dose rate.
- Accumulated dose.
- Measurement quality.
- Signal validity.

Measurements are validated, converted into structured science records, encoded into binary payloads, and assigned integrity hashes before routing.

### 4. LDEX Science Data

The LDEX pipeline simulates lunar dust measurements, including:

- Dust counts.
- Impact rate.
- Particle mass.
- Measurement quality.
- Signal validity.

Validated measurements are packaged into structured science records and binary payloads before being forwarded through the CDH pipeline.

## Project Structure

```text
CDH-Demo/
└── lidar_demo/
    ├── demo.py
    ├── lidar_sensor.py
    ├── camera_sensor.py
    ├── rad_sensor.py
    ├── ldex_sensor.py
    ├── ai_processor.py
    ├── cfs_bridge.py
    └── fprime_telecom_bridge.py
```

### Core Components

| Component | Responsibility |
|---|---|
| `demo.py` | Runs the end-to-end software demonstration. |
| `lidar_sensor.py` | Generates simulated LiDAR range telemetry. |
| `camera_sensor.py` | Simulates camera frame acquisition and metadata. |
| `rad_sensor.py` | Generates structured radiation science measurements. |
| `ldex_sensor.py` | Generates structured lunar dust measurements. |
| `ai_processor.py` | Represents onboard AI processing and data analysis. |
| `cfs_bridge.py` | Simulates OBC-to-cFS data routing. |
| `fprime_telecom_bridge.py` | Generates prototype F´ telemetry packets. |

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Image Processing | OpenCV |
| Numerical Processing | NumPy |
| Flight Software Architecture | NASA cFS concepts, F´ interface concepts |
| Onboard Processing Target | NVIDIA Jetson Orin NX interface |
| Data Integrity | SHA-256 |
| Development | Git, GitHub, Python virtual environments |

## Running the Demonstration

### Prerequisites

- Python 3
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Vikas-Krishna1/CDH-Demo.git
cd CDH-Demo
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install numpy opencv-python
```

### 4. Run the demonstration

```bash
python lidar_demo/demo.py
```

## Expected Demonstration Flow

The end-to-end demonstration covers:

1. Simulated instrument data collection.
2. OBC and cFS routing.
3. LiDAR and camera processing.
4. RAD and LDEX science data validation.
5. Structured telemetry and science-data packaging.
6. Payload integrity hashing.
7. Prototype F´ telemetry packet generation.

## Data Integrity

The prototype uses SHA-256 hashing for selected data payloads and telemetry packets.

The hashes provide a mechanism for detecting changes to data between processing stages.

**Important:** SHA-256 provides integrity verification; it does not encrypt data or provide authentication by itself.

## Current Implementation Scope

The repository is a simulated software proof of concept.

| Capability | Current implementation |
|---|---|
| Instrument data | Simulated |
| OBC communication | Prototype interface |
| cFS communication | Simulated bridge |
| Jetson processing | Software interface |
| F´ telemetry | Prototype packet bridge |
| Telecommunications | Simulated interface |
| Physical rover integration | Not implemented |

The demonstration does not currently communicate with physical rover hardware, an actual Jetson Orin NX, a deployed NASA cFS instance, an integrated F´ flight-software system, or an operational telecommunications system.

## Future Development

Potential extensions include:

- Physical sensor and hardware integration.
- Actual OBC and cFS Software Bus integration.
- Jetson Orin NX deployment.
- Point-cloud processing and terrain classification.
- Object and hazard detection.
- Sensor fusion.
- TensorRT-optimized inference.
- Direct F´ component and port integration.
- Hardware communications and telecommunications integration.

## Engineering Focus

This project demonstrates experience with:

- Command and Data Handling architecture.
- Multi-instrument telemetry pipelines.
- Data validation and structured payloads.
- Interface design and subsystem integration.
- Onboard processing concepts.
- Software-based system prototyping.
- Data integrity verification.

## Disclaimer

This repository is a software proof of concept and simulation. It is **not flight-qualified software** and is not an operational rover control or communications system.

Its purpose is to demonstrate the proposed L'Base: Erebus CDH architecture and provide a foundation for future hardware and flight-software integration.

## Project Information

- **Mission Concept:** L'Base: Erebus
- **Subsystem:** Command and Data Handling (CDH)
- **Project Type:** Software Architecture Demonstration
- **Status:** End-to-End Simulation Demonstrated

**Author:** Vikas Krishna

Repository: [CDH-Demo](https://github.com/Vikas-Krishna1/CDH-Demo)
