# L'Base: Erebus CDH Software Demonstration

## Overview

This repository contains a prototype software demonstration of the **Command and Data Handling (CDH)** architecture for the **L'Base: Erebus** mission concept.

The project demonstrates an end-to-end simulated data flow between multiple rover instruments, the Onboard Computer (OBC), Core Flight System (cFS), an NVIDIA Jetson Orin NX AI processing interface, an F' Prime telemetry bridge, and the telecommunications subsystem.

The current implementation is a **software proof of concept** and uses simulated sensor data. It is intended to demonstrate the proposed CDH architecture and data flow before integration with physical hardware and flight software.

---

## System Architecture

```text
                         ┌──────────────┐
                         │    LiDAR     │
                         └──────┬───────┘
                                │
                         ┌──────▼───────┐
                         │     OBC      │
                         └──────┬───────┘
                                │
                         ┌──────▼───────┐
                         │     cFS      │
                         └──────┬───────┘
                                │
                         ┌──────▼─────────────┐
                         │ NVIDIA Jetson Orin │
                         │     NX / AI        │
                         └──────┬─────────────┘
                                │
                                ▼
                         ┌──────────────┐
                         │  F' Bridge   │
                         └──────┬───────┘
                                │
                                ▼
                         ┌──────────────┐
                         │    F' / CDH  │
                         └──────┬───────┘
                                │
                                ▼
                         ┌──────────────┐
                         │ Telecommunications │
                         └──────────────┘


Camera ───→ OBC → cFS → AI Processing → F' Bridge

RAD ──────→ OBC → cFS → Science Data → F'

LDEX ─────→ OBC → cFS → Science Data → F'
```

---

# Current Data Flow

The current software demonstration supports four simulated instruments:

* LiDAR
* Camera
* RAD radiation instrument
* LDEX lunar dust instrument

### LiDAR Pipeline

```text
LiDAR
  ↓
OBC
  ↓
cFS
  ↓
NVIDIA Jetson Orin NX
  ↓
LiDAR Processing
  ↓
F' Telemetry Bridge
  ↓
Telecommunications
```

The current LiDAR processing performs:

* Telemetry validation
* Range conversion
* Point representation
* Minimum distance calculation
* Maximum distance calculation
* Average distance calculation
* Basic obstacle detection
* Navigation status generation

The current implementation uses basic geometric analysis as a placeholder for future AI-based terrain analysis and navigation processing.

---

## Camera Pipeline

```text
Camera
  ↓
OBC
  ↓
cFS
  ↓
NVIDIA Jetson Orin NX
  ↓
Camera Processing
  ↓
F' Telemetry Bridge
  ↓
Telecommunications
```

The current camera implementation demonstrates:

* Camera initialization
* Frame acquisition
* Metadata generation
* Frame validation
* Integrity hashing
* OBC/cFS routing
* Camera frame processing

The AI processor currently analyzes frame metadata such as:

* Frame resolution
* Number of channels
* Pixel count
* Frame validity

Future versions may include:

* Object detection
* Terrain classification
* Hazard detection
* Semantic segmentation
* Sensor fusion
* TensorRT-accelerated inference

---

## RAD Science Data Pipeline

```text
RAD Instrument
  ↓
Raw Measurements
  ↓
RADMeasurement
  ↓
Validation
  ↓
Science Record
  ↓
Binary Encoding
  ↓
Integrity Hash
  ↓
OBC / cFS
  ↓
F' Telemetry
```

The RAD prototype currently simulates:

* Particle counts
* Radiation dose rate
* Accumulated dose
* Measurement quality
* Signal validity

Each measurement is validated and converted into a structured science record before being encoded into a binary payload.

---

## LDEX Science Data Pipeline

```text
LDEX Instrument
  ↓
Raw Dust Measurements
  ↓
LDEXMeasurement
  ↓
Validation
  ↓
Science Record
  ↓
Binary Encoding
  ↓
Integrity Hash
  ↓
OBC / cFS
  ↓
F' Telemetry
```

The LDEX prototype currently simulates:

* Dust counts
* Impact rate
* Particle mass
* Measurement quality
* Signal validity

The measurement is validated and packaged into a structured science data record before being forwarded through the CDH pipeline.

---

# Project Structure

```text
lidar_demo/
│
├── demo.py
│
├── lidar_sensor.py
├── camera_sensor.py
├── rad_sensor.py
├── ldex_sensor.py
│
├── ai_processor.py
│
├── cfs_bridge.py
├── fprime_telecom_bridge.py
│
└── README.md
```

### `demo.py`

Runs the complete end-to-end CDH software demonstration.

### `lidar_sensor.py`

Simulates LiDAR measurements and generates standardized range telemetry.

### `camera_sensor.py`

Simulates camera frame acquisition and generates frame metadata.

### `rad_sensor.py`

Simulates radiation science measurements and creates structured science records and binary payloads.

### `ldex_sensor.py`

Simulates lunar dust measurements and creates structured science records and binary payloads.

### `ai_processor.py`

Represents the NVIDIA Jetson Orin NX AI processing interface.

Current functionality includes:

* LiDAR processing
* Distance analysis
* Obstacle detection
* Navigation status generation
* Camera frame processing
* Camera metadata analysis
* Data packaging
* Integrity checksum generation

### `cfs_bridge.py`

Simulates routing standardized data between the OBC and the Core Flight System.

### `fprime_telecom_bridge.py`

Converts AI and science data into prototype telemetry packets representing the interface between Python-based processing and NASA F' Prime.

---

# Running the Demonstration

## 1. Clone the Repository

```bash
git clone <repository-url>
cd lidar_demo
```

## 2. Create a Virtual Environment

```bash
python3 -m venv myenv
```

## 3. Activate the Virtual Environment

### macOS / Linux

```bash
source myenv/bin/activate
```

### Windows

```bash
myenv\Scripts\activate
```

## 4. Install Dependencies

```bash
pip install numpy opencv-python
```

## 5. Run the Demo

```bash
python demo.py
```

---

# Expected Demonstration Flow

Running `demo.py` demonstrates:

```text
✓ LiDAR data collected

✓ LiDAR routed through OBC/cFS

✓ LiDAR AI processing demonstrated

✓ Camera frame collected

✓ Camera metadata routed through cFS

✓ Camera AI processing demonstrated

✓ RAD science data collected

✓ RAD data routed through CDH

✓ LDEX science data collected

✓ LDEX data routed through CDH

✓ AI results converted to F' telemetry

✓ Science instrument data packaged

✓ F' telecommunications packets generated
```

---

# Data Integrity

The prototype uses SHA-256 hashes to provide integrity verification for selected payloads and telemetry packets.

SHA-256 is used to detect whether data has been modified or corrupted.

> **Note:** SHA-256 hashing provides integrity verification. It does not encrypt the transmitted data.

---

# Current Status

The current implementation is a **simulated proof of concept**.

The following interfaces are currently simulated or represented by prototype software interfaces:

* Physical LiDAR
* Physical camera
* RAD instrument communication
* LDEX instrument communication
* OBC to cFS communication
* OBC to NVIDIA Jetson communication
* Python AI to F' interface
* F' to telecommunications interface

The current software demonstrates the intended logical data flow between these components.

---

# Future Development

Potential future development includes:

* Physical LiDAR integration
* Physical camera integration
* Physical RAD instrument integration
* Physical LDEX instrument integration
* Real OBC communication interfaces
* Actual cFS Software Bus integration
* NVIDIA Jetson Orin NX hardware deployment
* Point-cloud processing
* Object detection
* Terrain classification
* Hazard detection
* Sensor fusion
* TensorRT optimization
* AI model training and deployment
* Direct F' component and port integration
* X-Band SDR integration

---

# Purpose

This project was developed as a software proof of concept supporting the proposed **L'Base: Erebus CDH architecture**.

Its purpose is to demonstrate that data from multiple rover instruments can be collected, validated, processed, packaged, and routed through a unified CDH pipeline toward onboard processing and telecommunications.

The current version focuses on demonstrating the **architecture and end-to-end data flow**. Simulated data and prototype interfaces will be replaced or extended as hardware and flight software integration progresses.

---

# Disclaimer

This repository is a prototype and simulation.

It is **not flight-qualified software** and does not currently communicate with physical rover hardware, an actual NVIDIA Jetson Orin NX, NASA cFS, NASA F' Prime, or an X-Band telecommunications system.

The project is intended to demonstrate the proposed CDH software architecture and provide a foundation for future hardware and flight software integration.

---

## L'Base: Erebus

**Subsystem:** Command and Data Handling (CDH)

**Current Version:** Software Architecture Demonstration / Proof of Concept

**Status:** End-to-End Simulation Successfully Demonstrated
