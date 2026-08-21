# demo.py — Erebus CDH End-to-End Demonstration


"""L'Base: Erebus CDH End-to-End Demonstration

Demonstrates the current CDH software architecture:

                        LiDAR
                          │
                          ▼
Camera ──┐             OBC / cFS
         │                 │
RAD ─────┼─────────────────┤
         │                 │
LDEX ────┘                 ▼
                     Data Routing
                          │
             ┌────────────┴────────────┐
             ▼                         ▼
       NVIDIA Jetson              Science Data
        AI Processing             Packaging
             │                         │
             └────────────┬────────────┘
                          ▼
                       NASA F'
                          │
                          ▼
                 Telecommunications
                          │
                          ▼
                       X-Band SDR
                          │
                          ▼
                      Earth / DSN


CURRENT STATUS:

    - Sensor interfaces are simulated/prototyped.
    - LiDAR and Camera data are processed by the
      NVIDIA Jetson Orin NX AI interface.
    - RAD and LDEX science data are routed as
      instrument telemetry.
    - cFS and F' interfaces are currently simulated.

FUTURE:

    Replace simulated interfaces with actual hardware,
    cFS Software Bus applications, and F' components.
"""

import json


# ============================================================
# SENSOR IMPORTS
# ============================================================

from lidar_sensor import read_lidar

from camera_sensor import CameraSensor


# ============================================================
# SCIENCE INSTRUMENT IMPORTS
#
# Update these import/function names if your actual
# RAD and LDEX files use different names.
# ============================================================

from rad_sensor import read_rad

from ldex_sensor import read_ldex


# ============================================================
# CDH / AI IMPORTS
# ============================================================

from ai_processor import AIProcessor

from cfs_bridge import (
    send_to_cfs,
    receive_camera_data,
    validate_camera_data,
    create_camera_cfs_packet,
    send_camera_to_cfs,
    forward_camera_to_ai,
)


# ============================================================
# F' TELEMETRY IMPORTS
# ============================================================

from fprime_telecom_bridge import (
    convert_ai_result_to_telemetry,
    send_to_fprime,
)


# ============================================================
# DISPLAY HELPER
# ============================================================

def section(title):
    """Print a clear section heading."""

    print("\n")
    print("=" * 60)
    print(title)
    print("=" * 60)


# ============================================================
# MAIN CDH DEMONSTRATION
# ============================================================

def main():

    print("\n")
    print("****************************************************")
    print("       L'BASE: EREBUS CDH SOFTWARE DEMO")
    print("****************************************************")

    print()
    print(
        "LiDAR + Camera + RAD + LDEX "
        "→ OBC → cFS → AI / F' → Telecoms"
    )
    print()

    # ========================================================
    # INITIALIZE AI PROCESSOR
    # ========================================================

    ai_processor = AIProcessor()


    # ========================================================
    # 1. LIDAR → OBC
    # ========================================================

    section("1. LiDAR → OBC")

    print("[LiDAR] Collecting sensor measurements...")

    lidar_data = read_lidar()

    print(
        f"[OBC] Received "
        f"{len(lidar_data)} LiDAR measurements."
    )


    # ========================================================
    # 2. LIDAR → cFS
    # ========================================================

    section("2. LiDAR → cFS")

    print("[OBC] Routing LiDAR data into cFS...")

    lidar_cfs_packet = send_to_cfs({

        "sensor": "LIDAR",

        "measurement_count":
            len(lidar_data),

        "data":
            lidar_data,
    })


    # ========================================================
    # 3. LIDAR → NVIDIA JETSON AI
    # ========================================================

    section("3. LiDAR → NVIDIA Jetson Orin NX")

    print(
        "[cFS] Forwarding LiDAR data "
        "for AI processing..."
    )

    lidar_ai_result = (
        ai_processor.receive_lidar_data(
            lidar_data
        )
    )

    print("[AI] LiDAR processing complete.")

    print(
        json.dumps(
            lidar_ai_result,
            indent=2
        )
    )


    # ========================================================
    # 4. CAMERA → OBC
    # ========================================================

    section("4. Camera → OBC")

    print("[Camera] Initializing camera interface...")

    camera = CameraSensor()

    camera.connect()

    camera_data = camera.gather_frame()

    camera.disconnect()

    camera_obc_data = receive_camera_data(
        camera_data
    )

    print(
        "[OBC] Camera frame received successfully."
    )


    # ========================================================
    # 5. CAMERA → cFS
    # ========================================================

    section("5. Camera → cFS")

    print(
        "[OBC] Validating camera data..."
    )

    camera_valid = validate_camera_data(
        camera_obc_data
    )

    if not camera_valid:

        raise ValueError(
            "Camera data validation failed."
        )

    camera_cfs_packet = (
        create_camera_cfs_packet(
            camera_obc_data
        )
    )

    send_camera_to_cfs(
        camera_cfs_packet
    )


    # ========================================================
    # 6. CAMERA → NVIDIA JETSON AI
    # ========================================================

    section("6. Camera → NVIDIA Jetson Orin NX")

    camera_ai_input = (
        forward_camera_to_ai(
            camera_obc_data
        )
    )

    print(
        "[AI] Forwarding camera frame "
        "to NVIDIA Jetson..."
    )

    camera_ai_result = (
        ai_processor.receive_camera_data(
            camera_ai_input
        )
    )

    print(
        "[AI] Camera processing complete."
    )

    print(
        json.dumps(
            camera_ai_result,
            indent=2
        )
    )


    # ========================================================
    # 7. RAD → OBC → cFS
    # ========================================================

    section("7. RAD → OBC → cFS")

    print(
        "[RAD] Collecting radiation measurements..."
    )

    rad_data = read_rad()

    print(
        "[OBC] Received RAD science data."
    )

    rad_cfs_packet = send_to_cfs({

        "sensor": "RAD",

        "type":
            "SCIENCE_DATA",

        "data":
            rad_data,
    })


    # ========================================================
    # 8. LDEX → OBC → cFS
    # ========================================================

    section("8. LDEX → OBC → cFS")

    print(
        "[LDEX] Collecting dust measurements..."
    )

    ldex_data = read_ldex()

    print(
        "[OBC] Received LDEX science data."
    )

    ldex_cfs_packet = send_to_cfs({

        "sensor": "LDEX",

        "type":
            "SCIENCE_DATA",

        "data":
            ldex_data,
    })


    # ========================================================
    # 9. AI RESULTS → F'
    # ========================================================

        # ========================================================
    # 9. AI RESULTS → F'
    # ========================================================

    section("9. NVIDIA Jetson / AI → F'")

    print(
        "[Bridge] Converting LiDAR AI result "
        "to F' telemetry..."
    )

    lidar_telemetry, lidar_sensor = (
        convert_ai_result_to_telemetry(
            lidar_ai_result
        )
    )

    lidar_fprime_packet = (
        send_to_fprime(
            lidar_telemetry,
            lidar_sensor
        )
    )

    print(
        "\n[Bridge] Converting Camera AI result "
        "to F' telemetry..."
    )

    camera_telemetry, camera_sensor = (
        convert_ai_result_to_telemetry(
            camera_ai_result
        )
    )

    camera_fprime_packet = (
        send_to_fprime(
            camera_telemetry,
            camera_sensor
        )
    )


        # ========================================================
    # 10. SCIENCE DATA → F'
    # ========================================================

    section("10. Science Instrument Data → F'")

    # --------------------------------------------------------
    # RAD → F'
    # --------------------------------------------------------

    print(
        "[CDH] Preparing RAD science telemetry..."
    )

    rad_fprime_telemetry = {
        "instrument": "RAD",
        "type": "SCIENCE_DATA",
        "data": {
            "science_record":
                rad_data["science_record"]
        }
    }

    rad_fprime_packet = send_to_fprime(
        rad_fprime_telemetry,
        "RAD"
    )


    # --------------------------------------------------------
    # LDEX → F'
    # --------------------------------------------------------

    print(
        "\n[CDH] Preparing LDEX science telemetry..."
    )

    ldex_fprime_telemetry = {
        "instrument": "LDEX",
        "type": "SCIENCE_DATA",
        "data": {
            "science_record":
                ldex_data["science_record"]
        }
    }

    ldex_fprime_packet = send_to_fprime(
        ldex_fprime_telemetry,
        "LDEX"
    )
    # ========================================================
    # FINAL STATUS
    # ========================================================

    section("CDH DATA FLOW COMPLETE")

    print("✓ LiDAR data collected")
    print("✓ LiDAR routed through OBC/cFS")
    print("✓ LiDAR AI processing demonstrated")

    print("✓ Camera frame collected")
    print("✓ Camera metadata routed through cFS")
    print("✓ Camera AI processing demonstrated")

    print("✓ RAD science data collected")
    print("✓ RAD data routed through CDH")

    print("✓ LDEX science data collected")
    print("✓ LDEX data routed through CDH")

    print("✓ AI results converted to F' telemetry")
    print("✓ Science instrument data packaged")
    print("✓ F' telecommunications packets generated")

    print(
        "\nCurrent demonstration status: SUCCESS"
    )

    print("\nFuture hardware interfaces:")

    print(
        "  • Physical LiDAR → OBC"
    )

    print(
        "  • Physical Camera → OBC"
    )

    print(
        "  • RAD → OBC science interface"
    )

    print(
        "  • LDEX → OBC science interface"
    )

    print(
        "  • OBC ↔ cFS Software Bus"
    )

    print(
        "  • OBC ↔ NVIDIA Jetson Orin NX"
    )

    print(
        "  • AI ↔ F' port/telemetry interface"
    )

    print(
        "  • F' ↔ X-Band SDR"
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()

