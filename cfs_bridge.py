"""
OBC / cFS Interface
L'Base: Erebus CDH Subsystem

Current development architecture:

                    ┌───────────────┐
                    │    LiDAR      │
                    └───────┬───────┘
                            ↓
                    ┌───────────────┐
                    │      OBC      │
                    └───────┬───────┘
                            ↓
                    ┌───────────────┐
                    │      cFS      │
                    └───────┬───────┘
                            ↓
                    ┌───────────────┐
                    │ NVIDIA Jetson │
                    │ AI Processing │
                    └───────┬───────┘
                            ↓
                         F' Prime
                            ↓
                     Telecommunications


                    ┌───────────────┐
                    │    Camera     │
                    └───────┬───────┘
                            ↓
                           OBC
                            ↓
                           cFS
                            ↓
                    NVIDIA Jetson AI
                            ↓
                         F' Prime


                    ┌───────────────┐
                    │      RAD      │
                    └───────┬───────┘
                            ↓
                           OBC
                            ↓
                           cFS
                            ↓
                    CDH Data Management
                            ↓
                      Onboard Storage
                            ↓
                   F' / Telecommunications


                    ┌───────────────┐
                    │     LDEX      │
                    └───────┬───────┘
                            ↓
                           OBC
                            ↓
                           cFS
                            ↓
                    CDH Data Management
                            ↓
                      Onboard Storage
                            ↓
                   F' / Telecommunications


CURRENT STATUS:
    - LiDAR processing is simulated.
    - Camera processing is simulated.
    - AI processing is simulated through Python.
    - cFS communication is simulated.
    - Science instrument routing is simulated.
    - Storage and telecommunications routing are placeholders.

FUTURE INTEGRATION:
    - Physical LiDAR hardware
    - Physical camera hardware
    - RAD instrument hardware
    - LDEX instrument hardware
    - Actual cFS Software Bus
    - SpaceCube OBC interfaces
    - NVIDIA Jetson Orin NX interface
    - F' ports and telemetry channels
    - NAND Flash storage
    - X-Band telecommunications subsystem
"""

import json

from datetime import datetime

from lidar_sensor import read_lidar
from ai_processor import AIProcessor

from camera_sensor import CameraSensor

# Uncomment these once the files exist and their
# class/function names are finalized.

# from rad_sensor import RADSensor
# from ldex_sensor import LDEXSensor


# ============================================================
# GENERAL OBC → cFS INTERFACE
# ============================================================

def send_to_cfs(data: dict) -> dict:
    """
    Send data from the OBC into the simulated cFS layer.

    CURRENT VERSION:
        Creates and prints a standardized message.

    FUTURE VERSION:
        Replace this with the actual cFS Software Bus
        message interface.
    """

    print("\n[OBC → cFS]")

    message = {
        "timestamp": datetime.utcnow().isoformat(),

        "source": "OBC",

        "data": data
    }

    print(
        json.dumps(
            message,
            indent=2,
            default=str
        )
    )

    return message


# ============================================================
# LIDAR → OBC
# ============================================================

def receive_lidar_data() -> list:
    """
    Receive LiDAR measurements through the local
    LiDAR sensor interface.

    Current flow:

        LiDAR
          ↓
        lidar_sensor.py
          ↓
        OBC
    """

    print(
        "[LiDAR → OBC] Receiving LiDAR data..."
    )

    data = read_lidar()

    return data


# ============================================================
# LIDAR → AI PROCESSOR
# ============================================================

def send_to_ai_processor(
    lidar_data: list
) -> dict:
    """
    Send LiDAR data to the NVIDIA Jetson Orin NX
    AI processing interface.

    Current version:
        Uses the local Python AIProcessor.

    Future version:

        SpaceCube OBC
              ↓
        Ethernet / SpaceWire /
        PCIe / selected interface
              ↓
        NVIDIA Jetson Orin NX
    """

    print(
        "[OBC → NVIDIA Jetson Orin NX]"
    )

    ai = AIProcessor()

    result = ai.receive_lidar_data(
        lidar_data
    )

    return result


# ============================================================
# AI PROCESSOR → OBC
# ============================================================

def receive_ai_result(
    result: dict
) -> dict:
    """
    Receive AI processing results from the
    NVIDIA Jetson Orin NX.

    The OBC/CDH subsystem remains responsible for
    determining how the result is routed, stored,
    or transmitted.
    """

    print(
        "[NVIDIA Jetson Orin NX → OBC]"
    )

    return result


# ============================================================
# COMPLETE LIDAR PIPELINE
# ============================================================

def process_lidar_pipeline() -> dict:
    """
    Execute the complete LiDAR data pipeline.

    LiDAR
      ↓
    OBC
      ↓
    NVIDIA Jetson AI
      ↓
    OBC
      ↓
    cFS
      ↓
    Future F' / Telecommunications
    """

    # --------------------------------------------------------
    # STEP 1: Receive LiDAR data
    # --------------------------------------------------------

    lidar_data = receive_lidar_data()

    # --------------------------------------------------------
    # STEP 2: Send to AI processor
    # --------------------------------------------------------

    ai_result = send_to_ai_processor(
        lidar_data
    )

    # --------------------------------------------------------
    # STEP 3: Receive AI result
    # --------------------------------------------------------

    processed_result = receive_ai_result(
        ai_result
    )

    # --------------------------------------------------------
    # STEP 4: Create CDH packet
    # --------------------------------------------------------

    cdh_packet = {
        "type": "AI_NAVIGATION_DATA",

        "sensor": "LIDAR",

        "result": processed_result
    }

    # --------------------------------------------------------
    # STEP 5: Send into cFS
    # --------------------------------------------------------

    cfs_message = send_to_cfs(
        cdh_packet
    )

    return cfs_message


# ============================================================
# CAMERA → OBC
# ============================================================

def receive_camera_data(
    camera_data: dict
) -> dict:
    """
    Receive standardized camera data from CameraSensor.

    Expected structure:

    {
        "frame": ...,
        "metadata": {...},
        "integrity_hash": "..."
    }
    """

    print(
        "[Camera → OBC] Receiving camera data..."
    )

    return camera_data


# ============================================================
# CAMERA DATA VALIDATION
# ============================================================

def validate_camera_data(
    camera_data: dict
) -> bool:
    """
    Validate camera data before forwarding it
    through the CDH architecture.
    """

    required_fields = [
        "frame",
        "metadata",
        "integrity_hash",
    ]

    for field in required_fields:

        if field not in camera_data:

            print(
                f"[OBC] Camera data missing: {field}"
            )

            return False

    print(
        "[OBC] Camera data validation successful."
    )

    return True


# ============================================================
# CREATE CAMERA cFS PACKET
# ============================================================

def create_camera_cfs_packet(
    camera_data: dict
) -> dict:
    """
    Create a standardized camera metadata packet.

    The image frame itself is handled separately because
    image data can be significantly larger than normal
    spacecraft telemetry.

    The metadata can move through cFS while the frame
    can be forwarded to the AI processor.
    """

    metadata = camera_data["metadata"]

    cfs_packet = {

        "type": "CAMERA_DATA",

        "sensor": "CAMERA",

        "frame_id": metadata.get(
            "frame_id"
        ),

        "timestamp": metadata.get(
            "timestamp"
        ),

        "metadata": metadata,

        "integrity_hash": camera_data[
            "integrity_hash"
        ],
    }

    return cfs_packet


# ============================================================
# CAMERA → cFS
# ============================================================

def send_camera_to_cfs(
    cfs_packet: dict
) -> dict:
    """
    Route camera metadata through the OBC into cFS.

    The actual image frame remains separate from the
    standard metadata packet.
    """

    print(
        "\n[OBC → cFS]"
    )

    print(
        "[OBC] Routing camera metadata into cFS..."
    )

    return send_to_cfs(
        cfs_packet
    )


# ============================================================
# CAMERA → AI PROCESSOR
# ============================================================

def forward_camera_to_ai(
    camera_data: dict
) -> dict:
    """
    Prepare camera data for NVIDIA Jetson AI processing.

    Preserves the standardized top-level camera fields
    required by AIProcessor.receive_camera_data().

    Current flow:

        Camera
          ↓
        OBC
          ↓
        cFS
          ↓
        NVIDIA Jetson
          ↓
        AI Processing
    """

    print(
        "[cFS] Forwarding camera frame "
        "for AI processing..."
    )

    return {
        # ----------------------------------------------------
        # Required by AIProcessor.receive_camera_data()
        # ----------------------------------------------------

        "timestamp": camera_data[
            "timestamp"
        ],

        "frame_id": camera_data[
            "frame_id"
        ],

        "width": camera_data[
            "width"
        ],

        "height": camera_data[
            "height"
        ],

        "channels": camera_data.get(
            "channels",
            3
        ),

        # ----------------------------------------------------
        # Camera frame
        # ----------------------------------------------------

        "frame_data": camera_data.get(
            "frame_data",
            camera_data.get("frame")
        ),

        # Keep existing frame alias
        "frame": camera_data.get(
            "frame",
            camera_data.get("frame_data")
        ),

        # ----------------------------------------------------
        # Existing metadata / integrity information
        # ----------------------------------------------------

        "metadata": camera_data[
            "metadata"
        ],

        "integrity_hash": camera_data[
            "integrity_hash"
        ],

        "quality": camera_data.get(
            "quality",
            100
        ),

        "signal_valid": camera_data.get(
            "signal_valid",
            True
        ),
    }


# ============================================================
# COMPLETE CAMERA PIPELINE
# ============================================================

def process_camera_pipeline(
    camera_data: dict
) -> dict:
    """
    Execute the current camera CDH pipeline.

    Camera
      ↓
    OBC
      ↓
    Validation
      ↓
    cFS Metadata
      ↓
    NVIDIA Jetson AI
      ↓
    Future F'
    """

    # --------------------------------------------------------
    # STEP 1: Receive camera data
    # --------------------------------------------------------

    received_data = receive_camera_data(
        camera_data
    )

    # --------------------------------------------------------
    # STEP 2: Validate camera data
    # --------------------------------------------------------

    if not validate_camera_data(
        received_data
    ):

        raise ValueError(
            "Camera data validation failed."
        )

    # --------------------------------------------------------
    # STEP 3: Create cFS metadata packet
    # --------------------------------------------------------

    cfs_packet = create_camera_cfs_packet(
        received_data
    )

    # --------------------------------------------------------
    # STEP 4: Send metadata into cFS
    # --------------------------------------------------------

    cfs_message = send_camera_to_cfs(
        cfs_packet
    )

    # --------------------------------------------------------
    # STEP 5: Prepare image frame for AI
    # --------------------------------------------------------

    ai_input = forward_camera_to_ai(
        received_data
    )

    return {

        "cfs_message": cfs_message,

        "ai_input": ai_input
    }


# ============================================================
# SCIENCE INSTRUMENT → OBC
# ============================================================

def receive_science_instrument_data(
    instrument_data: dict
) -> dict:
    """
    Receive standardized science data from an instrument.

    Intended for:

        - RAD
        - LDEX
        - Future science payloads

    Science instruments do not currently use the
    AI processing pipeline.

    Data flow:

        Science Instrument
              ↓
             OBC
              ↓
             cFS
              ↓
        CDH Data Management
              ↓
            Storage
              ↓
        F' / Telecommunications
    """

    instrument = instrument_data.get(
        "instrument",
        "UNKNOWN"
    )

    print(
        f"[OBC] Receiving {instrument} "
        "science data..."
    )

    return instrument_data


# ============================================================
# SCIENCE DATA VALIDATION
# ============================================================

def validate_science_instrument_data(
    instrument_data: dict
) -> bool:
    """
    Validate science instrument data before it enters
    the cFS/CDH pipeline.

    Required standardized fields:

        instrument
        timestamp
        data
        integrity_hash
    """

    required_fields = [

        "instrument",

        "timestamp",

        "data",

        "integrity_hash",
    ]

    for field in required_fields:

        if field not in instrument_data:

            print(
                f"[OBC] Science data missing: "
                f"{field}"
            )

            return False

    print(
        "[OBC] Science instrument data "
        "validation successful."
    )

    return True


# ============================================================
# CREATE SCIENCE cFS PACKET
# ============================================================

def create_science_cfs_packet(
    instrument_data: dict
) -> dict:
    """
    Create a standardized cFS packet for science data.

    This supports:

        - RAD
        - LDEX
        - Future science instruments

    The internal measurement structure can differ
    between instruments while the outer CDH packet
    structure remains standardized.
    """

    cfs_packet = {

        "type": "SCIENCE_DATA",

        "instrument": instrument_data.get(
            "instrument",
            "UNKNOWN"
        ),

        "timestamp": instrument_data.get(
            "timestamp"
        ),

        "data": instrument_data.get(
            "data",
            {}
        ),

        "encoding": instrument_data.get(
            "encoding",
            "UNKNOWN"
        ),

        "integrity_hash": instrument_data.get(
            "integrity_hash"
        ),
    }

    return cfs_packet


# ============================================================
# SCIENCE DATA → cFS
# ============================================================

def send_science_to_cfs(
    cfs_packet: dict
) -> dict:
    """
    Route science instrument data into cFS.

    Intended for:

        - RAD
        - LDEX
        - Future science payloads

    No AI processing occurs in this path.
    """

    instrument = cfs_packet.get(
        "instrument",
        "UNKNOWN"
    )

    print(
        f"\n[OBC → cFS]"
    )

    print(
        f"[OBC] Routing {instrument} "
        "science data into cFS..."
    )

    return send_to_cfs(
        cfs_packet
    )


# ============================================================
# CDH SCIENCE DATA MANAGEMENT
# ============================================================

def route_science_data(
    cfs_packet: dict
) -> dict:
    """
    Determine how science data should be handled.

    Current version:
        Uses a simulated routing decision.

    Future version will consider:

        - Data priority
        - Storage capacity
        - Communications availability
        - Energy availability
        - Thermal state
        - Mission operations
        - Science priority

    Possible destinations:

        - Short-term storage
        - Long-term NAND Flash
        - F' telemetry
        - Telecommunications subsystem
    """

    instrument = cfs_packet.get(
        "instrument",
        "UNKNOWN"
    )

    print(
        f"[CDH] Evaluating {instrument} "
        "science data for routing..."
    )

    routing_result = {

        "instrument": instrument,

        "destination": "SHORT_TERM_STORAGE",

        "status": (
            "QUEUED_FOR_DATA_MANAGEMENT"
        ),
    }

    return routing_result


# ============================================================
# COMPLETE SCIENCE INSTRUMENT PIPELINE
# ============================================================

def process_science_instrument_pipeline(
    instrument_data: dict
) -> dict:
    """
    Execute the complete CDH pipeline for a
    science instrument.

    Intended for:

        RAD
        LDEX

    Pipeline:

        Instrument
            ↓
        OBC
            ↓
        Validation
            ↓
        Packet Creation
            ↓
        cFS
            ↓
        CDH Data Management
            ↓
        Short-Term Storage
            ↓
        Future NAND / F' / Telecom
    """

    # --------------------------------------------------------
    # STEP 1: Receive instrument data
    # --------------------------------------------------------

    received_data = (
        receive_science_instrument_data(
            instrument_data
        )
    )

    # --------------------------------------------------------
    # STEP 2: Validate instrument data
    # --------------------------------------------------------

    if not validate_science_instrument_data(
        received_data
    ):

        raise ValueError(
            "Science instrument data "
            "validation failed."
        )

    # --------------------------------------------------------
    # STEP 3: Create cFS packet
    # --------------------------------------------------------

    cfs_packet = (
        create_science_cfs_packet(
            received_data
        )
    )

    # --------------------------------------------------------
    # STEP 4: Send to cFS
    # --------------------------------------------------------

    cfs_message = send_science_to_cfs(
        cfs_packet
    )

    # --------------------------------------------------------
    # STEP 5: CDH data management
    # --------------------------------------------------------

    routing_result = route_science_data(
        cfs_packet
    )

    print(
        "\n[CDH] Science data routing decision:"
    )

    print(
        json.dumps(
            routing_result,
            indent=2
        )
    )

    return {

        "cfs_message": cfs_message,

        "routing": routing_result
    }


# ============================================================
# RAD PIPELINE
# ============================================================

def process_rad_pipeline(
    rad_data: dict
) -> dict:
    """
    Process RAD science data through the
    standard CDH science pipeline.

    Flow:

        RAD
         ↓
        OBC
         ↓
        cFS
         ↓
        Data Management
         ↓
        Storage / Future Telecom
    """

    print(
        "\n=========================================="
    )

    print(
        "RAD SCIENCE DATA PIPELINE"
    )

    print(
        "=========================================="
    )

    return process_science_instrument_pipeline(
        rad_data
    )


# ============================================================
# LDEX PIPELINE
# ============================================================

def process_ldex_pipeline(
    ldex_data: dict
) -> dict:
    """
    Process LDEX science data through the
    standard CDH science pipeline.

    Flow:

        LDEX
         ↓
        OBC
         ↓
        cFS
         ↓
        Data Management
         ↓
        Storage / Future Telecom
    """

    print(
        "\n=========================================="
    )

    print(
        "LDEX SCIENCE DATA PIPELINE"
    )

    print(
        "=========================================="
    )

    return process_science_instrument_pipeline(
        ldex_data
    )


# ============================================================
# OTHER SUBSYSTEM TELEMETRY
# ============================================================

def receive_subsystem_telemetry() -> dict:
    """
    Placeholder for telemetry from other rover subsystems.

    Future telemetry may include:

        - Power / EPS
        - Thermal
        - Mobility
        - Mechanical
        - Robotic arm
        - Navigation
        - Communications
        - Storage
        - OBC health
        - Battery status
        - AI processor health

    These telemetry streams will eventually be routed
    through the OBC/cFS architecture.
    """

    return {

        "status":
            "WAITING_FOR_SUBSYSTEM_TELEMETRY"
    }


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print(
        "=========================================="
    )

    print(
        "L'Base: Erebus CDH OBC / cFS Interface"
    )

    print(
        "=========================================="
    )

    # --------------------------------------------------------
    # LIDAR DEMONSTRATION
    # --------------------------------------------------------

    print(
        "\nRunning LiDAR pipeline..."
    )

    try:

        process_lidar_pipeline()

    except Exception as error:

        print(
            f"[ERROR] LiDAR pipeline failed: "
            f"{error}"
        )

    # --------------------------------------------------------
    # RAD DEMONSTRATION
    #
    # Temporary simulated data.
    #
    # Eventually this data should come directly
    # from rad_sensor.py.
    # --------------------------------------------------------

    simulated_rad_data = {

        "instrument": "RAD",

        "timestamp":
            datetime.utcnow().isoformat(),

        "data": {

            "measurement_type":
                "RADIATION",

            "dose_rate":
                0.42,

            "unit":
                "mSv/day"
        },

        "encoding":
            "PDS4_ENCODED_BYTE_STREAM",

        "integrity_hash":
            "SIMULATED_RAD_HASH"
    }

    try:

        process_rad_pipeline(
            simulated_rad_data
        )

    except Exception as error:

        print(
            f"[ERROR] RAD pipeline failed: "
            f"{error}"
        )

    # --------------------------------------------------------
    # LDEX DEMONSTRATION
    #
    # Temporary simulated data.
    #
    # Eventually this data should come directly
    # from ldex_sensor.py.
    # --------------------------------------------------------

    simulated_ldex_data = {

        "instrument": "LDEX",

        "timestamp":
            datetime.utcnow().isoformat(),

        "data": {

            "measurement_type":
                "DUST_DETECTION",

            "particle_count":
                12,

            "impact_rate":
                0.35,

            "unit":
                "particles/sec"
        },

        "encoding":
            "PDS4_ENCODED_BYTE_STREAM",

        "integrity_hash":
            "SIMULATED_LDEX_HASH"
    }

    try:

        process_ldex_pipeline(
            simulated_ldex_data
        )

    except Exception as error:

        print(
            f"[ERROR] LDEX pipeline failed: "
            f"{error}"
        )

    # --------------------------------------------------------
    # OTHER SUBSYSTEM TELEMETRY
    # --------------------------------------------------------

    print(
        "\n=========================================="
    )

    print(
        "OTHER SUBSYSTEM TELEMETRY"
    )

    print(
        "=========================================="
    )

    telemetry = receive_subsystem_telemetry()

    print(
        json.dumps(
            telemetry,
            indent=2
        )
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print(
        "\n=========================================="
    )

    print(
        "CDH / cFS DEMONSTRATION COMPLETE"
    )

    print(
        "=========================================="
    )