# fprime_telecom_bridge.py

"""
F' Prime Telemetry Bridge
L'Base: Erebus CDH Subsystem

Software data flow:

    LiDAR / Camera
          ↓
         OBC
          ↓
         cFS
          ↓
    NVIDIA Jetson Orin NX
          ↓
    AI Processing
          ↓
    THIS BRIDGE
          ↓
       NASA F'
          ↓
 CDH / Telecommunications
          ↓
       X-Band SDR
          ↓
       Earth / DSN


CURRENT STATUS:

This file simulates the interface between the Python-based
AI processor and the F' Prime telecommunications component.

Supported AI instruments:

    - LiDAR
    - Camera

REAL HARDWARE INTEGRATION:

The send_to_fprime() function will eventually be replaced or
extended with the actual F' port, command, or telemetry
interface used by the CDH subsystem.
"""

import json
import time
import hashlib


# ============================================================
# DATA INTEGRITY
# ============================================================

def generate_checksum(data: dict) -> str:
    """
    Generate a SHA-256 checksum for telemetry data.

    SHA-256 provides data integrity verification.

    NOTE:
        This does NOT encrypt the telemetry.
    """

    encoded_data = json.dumps(
        data,
        sort_keys=True
    ).encode("utf-8")

    return hashlib.sha256(
        encoded_data
    ).hexdigest()


# ============================================================
# AI → F' TELEMETRY BRIDGE
# ============================================================

def send_to_fprime(
    telemetry: dict,
    sensor: str
) -> dict:
    """
    Send standardized AI telemetry toward F'.

    Parameters
    ----------
    telemetry : dict
        Compact telemetry generated from the AI result.

    sensor : str
        Instrument responsible for generating the data.

        Supported values:

            - LIDAR
            - CAMERA


    CURRENT VERSION:

    Creates and prints a simulated F' telemetry packet.


    FUTURE VERSION:

    Replace the simulation with an actual F' telemetry
    port or component interface.


    Data flow:

        NVIDIA Jetson Orin NX
                 ↓
            AI Processing
                 ↓
        Standardized Telemetry
                 ↓
           send_to_fprime()
                 ↓
            F' Component
                 ↓
        Telecommunications
    """

    telemetry_packet = {
        "source": "JETSON_ORIN_NX",

        "sensor": sensor,

        "type": "SCIENCE_DATA",

        "timestamp": time.time(),

        "payload": telemetry
    }

    # --------------------------------------------------------
    # Generate integrity checksum
    # --------------------------------------------------------

    telemetry_packet["checksum"] = generate_checksum(
        telemetry_packet
    )

    # --------------------------------------------------------
    # CURRENT F' SIMULATION
    # --------------------------------------------------------

    print("\n==========================================")
    print("[Python / AI → F']")
    print("==========================================")

    print(
        json.dumps(
            telemetry_packet,
            indent=2
        )
    )

    # --------------------------------------------------------
    # FUTURE F' INTEGRATION
    # --------------------------------------------------------
    #
    # Replace this section with the actual F' interface.
    #
    # Example conceptual flow:
    #
    # telemetry_port.send(
    #     telemetry_packet
    # )
    #
    # The exact implementation depends on the F' component,
    # ports, telemetry channels, and CDH architecture.
    # --------------------------------------------------------

    return telemetry_packet


# ============================================================
# LiDAR AI → STANDARDIZED TELEMETRY
# ============================================================

def convert_lidar_result_to_telemetry(
    ai_result: dict
) -> dict:
    """
    Convert LiDAR AI results into standardized telemetry.

    Expected AIProcessor output:

    {
        "processor": "NVIDIA Jetson Orin NX",
        "instrument": "LIDAR",
        "status": "SUCCESS",

        "analysis": {

            "point_count": ...,

            "average_distance_m": ...,

            "minimum_distance_m": ...,

            "maximum_distance_m": ...,

            "obstacle_count": ...,

            "navigation_status": ...
        }
    }
    """

    analysis = ai_result.get(
        "analysis",
        {}
    )

    telemetry = {

        "distance_m": analysis.get(
            "minimum_distance_m",
            0.0
        ),

        "classification": analysis.get(
            "navigation_status",
            "UNKNOWN"
        ),

        "point_count": analysis.get(
            "point_count",
            0
        ),

        "obstacle_count": analysis.get(
            "obstacle_count",
            0
        ),

        "average_distance_m": analysis.get(
            "average_distance_m",
            0.0
        ),

        "maximum_distance_m": analysis.get(
            "maximum_distance_m",
            0.0
        ),

        "processor": ai_result.get(
            "processor",
            "JETSON_ORIN_NX"
        ),

        "status": ai_result.get(
            "status",
            "UNKNOWN"
        )
    }

    return telemetry


# ============================================================
# CAMERA AI → STANDARDIZED TELEMETRY
# ============================================================

def convert_camera_result_to_telemetry(
    ai_result: dict
) -> dict:
    """
    Convert Camera AI results into standardized telemetry.

    Expected AIProcessor output:

    {
        "processor": "NVIDIA Jetson Orin NX",
        "instrument": "CAMERA",
        "status": "SUCCESS",

        "analysis": {

            "frame_width": ...,

            "frame_height": ...,

            "channels": ...,

            "pixel_count": ...,

            "estimated_data_values": ...,

            "frame_status": ...,

            "analysis_status": ...,

            "detected_object_count": ...,

            "terrain_classification": ...
        }
    }


    IMPORTANT:

    The full-resolution image frame is NOT placed directly
    into normal spacecraft telemetry.

    Instead, this bridge sends compact AI results such as:

        - frame dimensions
        - object counts
        - terrain classification
        - hazard information
        - processing status

    The original image can remain in onboard storage and
    later be transmitted separately if required.
    """

    analysis = ai_result.get(
        "analysis",
        {}
    )

    telemetry = {

        "frame_width": analysis.get(
            "frame_width",
            0
        ),

        "frame_height": analysis.get(
            "frame_height",
            0
        ),

        "channels": analysis.get(
            "channels",
            0
        ),

        "pixel_count": analysis.get(
            "pixel_count",
            0
        ),

        "frame_status": analysis.get(
            "frame_status",
            "UNKNOWN"
        ),

        "analysis_status": analysis.get(
            "analysis_status",
            "UNKNOWN"
        ),

        "detected_object_count": analysis.get(
            "detected_object_count",
            0
        ),

        "terrain_classification": analysis.get(
            "terrain_classification",
            "UNKNOWN"
        ),

        "processor": ai_result.get(
            "processor",
            "JETSON_ORIN_NX"
        ),

        "status": ai_result.get(
            "status",
            "UNKNOWN"
        )
    }

    return telemetry


# ============================================================
# UNIVERSAL AI TELEMETRY CONVERTER
# ============================================================

def convert_ai_result_to_telemetry(
    ai_result: dict
) -> tuple:
    """
    Automatically determine whether the AI result came from
    LiDAR or the Camera.

    Returns:

        telemetry
        sensor


    Example:

        telemetry, sensor = (
            convert_ai_result_to_telemetry(
                ai_result
            )
        )
    """

    instrument = ai_result.get(
        "instrument",
        "LIDAR"
    ).upper()

    # --------------------------------------------------------
    # LIDAR
    # --------------------------------------------------------

    if instrument == "LIDAR":

        telemetry = (
            convert_lidar_result_to_telemetry(
                ai_result
            )
        )

        sensor = "LIDAR"

        return telemetry, sensor

    # --------------------------------------------------------
    # CAMERA
    # --------------------------------------------------------

    elif instrument == "CAMERA":

        telemetry = (
            convert_camera_result_to_telemetry(
                ai_result
            )
        )

        sensor = "CAMERA"

        return telemetry, sensor

    # --------------------------------------------------------
    # UNKNOWN INSTRUMENT
    # --------------------------------------------------------

    else:

        raise ValueError(
            f"Unsupported AI instrument: "
            f"{instrument}"
        )


# ============================================================
# COMPLETE AI → F' PIPELINE
# ============================================================

def process_ai_result(
    ai_result: dict
) -> dict:
    """
    Execute the complete AI-to-F' telemetry pipeline.

    Data flow:

        AI Processor
              ↓
        AI Result
              ↓
        Determine Instrument
              ↓
        Convert to Telemetry
              ↓
        Generate F' Packet
              ↓
        Telecommunications
    """

    telemetry, sensor = (
        convert_ai_result_to_telemetry(
            ai_result
        )
    )

    packet = send_to_fprime(
        telemetry,
        sensor
    )

    return packet


# ============================================================
# TEST / DEVELOPMENT ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("==========================================")
    print("L'Base: Erebus F' Prime Bridge")
    print("==========================================")

    # --------------------------------------------------------
    # TEST LIDAR RESULT
    # --------------------------------------------------------

    lidar_ai_result = {

        "processor":
            "NVIDIA Jetson Orin NX",

        "instrument":
            "LIDAR",

        "status":
            "SUCCESS",

        "analysis": {

            "point_count":
                128,

            "minimum_distance_m":
                0.72,

            "maximum_distance_m":
                8.43,

            "average_distance_m":
                4.21,

            "obstacle_count":
                2,

            "navigation_status":
                "OBSTACLE_DETECTED"
        }
    }

    print("\nProcessing LiDAR telemetry...")

    lidar_packet = process_ai_result(
        lidar_ai_result
    )


    # --------------------------------------------------------
    # TEST CAMERA RESULT
    # --------------------------------------------------------

    camera_ai_result = {

        "processor":
            "NVIDIA Jetson Orin NX",

        "instrument":
            "CAMERA",

        "status":
            "SUCCESS",

        "analysis": {

            "frame_width":
                1920,

            "frame_height":
                1080,

            "channels":
                3,

            "pixel_count":
                2073600,

            "estimated_data_values":
                6220800,

            "frame_status":
                "VALID",

            "analysis_status":
                "IMAGE_AVAILABLE",

            "detected_object_count":
                0,

            "terrain_classification":
                "NOT_IMPLEMENTED"
        }
    }

    print("\nProcessing Camera telemetry...")

    camera_packet = process_ai_result(
        camera_ai_result
    )

