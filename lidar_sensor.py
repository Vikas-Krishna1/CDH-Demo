"""
LiDAR Sensor Interface
----------------------

Prototype CDH interface for the L'Base: Erebus rover.

Current mode:
    Simulated LiDAR

Future mode:
    Physical LiDAR connected to the OBC through the selected
    hardware interface (UART, USB, SPI, I2C, Ethernet, etc.).

Data flow:

    LiDAR
      ↓
    LidarSensor
      ↓
    Raw measurement
      ↓
    Conversion / filtering
      ↓
    Standardized LiDARMeasurement
      ↓
    Packet encoding / authentication
      ↓
    OBC / cFS
"""


from dataclasses import dataclass
import random
import time
import json
import math
import base64
import hashlib


# ============================================================
# STANDARDIZED LIDAR DATA STRUCTURE
# ============================================================

@dataclass
class LidarMeasurement:
    """
    Standardized LiDAR measurement used by the CDH software.

    Keeping a common data structure allows the simulated sensor
    to eventually be replaced by a physical LiDAR without
    changing the downstream CDH software.
    """

    timestamp: float
    distance_m: float
    quality: int
    distance_cm: float
    obstacle_detected: bool
    signal_valid: bool


# ============================================================
# LIDAR SENSOR
# ============================================================

class LidarSensor:

    def __init__(self, simulation: bool = True):
        """
        Initialize the LiDAR interface.

        simulation=True:
            Generate simulated LiDAR measurements.

        simulation=False:
            Use the physical LiDAR interface.

        IMPORTANT:
        The physical hardware interface should eventually be
        implemented ONLY inside the hardware-specific section
        of this class.
        """

        self.simulation = simulation
        self.connected = False

        # Example mission parameters.
        # These should eventually come from the actual LiDAR
        # specifications and mission requirements.
        self.min_range_m = 0.10
        self.max_range_m = 30.0

        # Example threshold used by the prototype to flag
        # nearby objects.
        self.obstacle_threshold_m = 2.0

    # ========================================================
    # CONNECTION
    # ========================================================

    def connect(self) -> None:
        """
        Establish communication with the LiDAR.
        """

        if self.simulation:

            print("[LiDAR] Connecting to simulated sensor...")

        else:

            print("[LiDAR] Connecting to physical LiDAR...")

            # =================================================
            # REAL LIDAR HOOKUP
            # =================================================
            #
            # IMPLEMENT THE ACTUAL HARDWARE CONNECTION HERE.
            #
            # Depending on the selected LiDAR, this may be:
            #
            #   UART:
            #       serial.Serial(...)
            #
            #   USB:
            #       vendor-specific USB driver
            #
            #   I2C:
            #       I2C bus initialization
            #
            #   SPI:
            #       SPI device initialization
            #
            #   Ethernet:
            #       TCP/UDP socket connection
            #
            # The exact implementation depends on the
            # LiDAR model selected by the mission.
            #
            # Example concept:
            #
            # self.device = PhysicalLidar(...)
            # self.device.connect()
            #
            # DO NOT implement this until the actual LiDAR
            # interface/protocol has been selected.
            # =================================================

        self.connected = True

        print("[LiDAR] Sensor connected.")

    # ========================================================
    # RAW DATA ACQUISITION
    # ========================================================

    def gather_raw_data(self) -> dict:
        """
        Acquire one raw LiDAR measurement.

        This represents the first stage of the CDH data flow:

            LiDAR → OBC

        Returns:
            Dictionary containing raw sensor information.
        """

        if not self.connected:
            raise RuntimeError("LiDAR sensor is not connected.")

        if self.simulation:

            # -----------------------------------------------
            # SIMULATED LIDAR
            # -----------------------------------------------

            raw_distance_m = round(
                random.uniform(
                    self.min_range_m,
                    self.max_range_m
                ),
                3
            )

            raw_quality = random.randint(80, 100)

        else:

            # =================================================
            # REAL LIDAR HOOKUP
            # =================================================
            #
            # Replace this section with the actual command
            # required by the selected LiDAR.
            #
            # Example concept:
            #
            # raw_packet = self.device.read()
            #
            # raw_distance_m = parse_distance(raw_packet)
            #
            # raw_quality = parse_quality(raw_packet)
            #
            # The physical sensor's documentation should be
            # used to determine the packet format.
            # =================================================

            raise NotImplementedError(
                "Physical LiDAR interface has not been implemented."
            )

        return {
            "timestamp": time.time(),
            "raw_distance_m": raw_distance_m,
            "raw_quality": raw_quality,
        }

    # ========================================================
    # SENSOR DATA CONVERSION
    # ========================================================

    def convert_measurement(self, raw_data: dict) -> LidarMeasurement:
        """
        Convert raw LiDAR data into standardized engineering data.

        This is where sensor-specific conversion equations can
        eventually be applied.

        Example:

            distance_cm = distance_m × 100

        Additional calibration equations can be added here when
        the physical LiDAR characteristics are known.
        """

        distance_m = raw_data["raw_distance_m"]
        quality = raw_data["raw_quality"]

        # ----------------------------------------------------
        # UNIT CONVERSION
        # ----------------------------------------------------

        distance_cm = distance_m * 100.0

        # ----------------------------------------------------
        # RANGE VALIDATION
        # ----------------------------------------------------

        signal_valid = (
            self.min_range_m
            <= distance_m
            <= self.max_range_m
        )

        # ----------------------------------------------------
        # OBSTACLE DETECTION
        # ----------------------------------------------------

        obstacle_detected = (
            signal_valid
            and distance_m <= self.obstacle_threshold_m
        )

        return LidarMeasurement(
            timestamp=raw_data["timestamp"],
            distance_m=distance_m,
            quality=quality,
            distance_cm=round(distance_cm, 2),
            obstacle_detected=obstacle_detected,
            signal_valid=signal_valid,
        )

    # ========================================================
    # DATA FILTERING
    # ========================================================

    def validate_measurement(
        self,
        measurement: LidarMeasurement
    ) -> bool:
        """
        Validate a LiDAR measurement before it enters the CDH
        processing pipeline.

        This prevents obviously invalid measurements from being
        forwarded to cFS/AI software.
        """

        if not measurement.signal_valid:
            return False

        if measurement.quality < 50:
            return False

        if math.isnan(measurement.distance_m):
            return False

        if math.isinf(measurement.distance_m):
            return False

        return True

    # ========================================================
    # PACKET CREATION
    # ========================================================

    def create_packet(
        self,
        measurement: LidarMeasurement
    ) -> bytes:
        """
        Convert the standardized measurement into a transport
        packet.

        This represents:

            LiDAR → OBC → cFS

        The packet is serialized into JSON for this prototype.

        A real flight implementation would likely use a defined
        binary telemetry packet / CCSDS-compatible structure
        rather than JSON.
        """

        packet = {
            "source": "LIDAR",
            "timestamp": measurement.timestamp,
            "distance_m": measurement.distance_m,
            "distance_cm": measurement.distance_cm,
            "quality": measurement.quality,
            "obstacle_detected": measurement.obstacle_detected,
            "signal_valid": measurement.signal_valid,
        }

        serialized = json.dumps(packet).encode("utf-8")

        return serialized

    # ========================================================
    # DATA INTEGRITY / AUTHENTICATION
    # ========================================================

    def generate_integrity_hash(self, packet: bytes) -> str:
        """
        Generate a SHA-256 integrity hash.

        This does NOT encrypt the data.

        It allows the receiving software to determine whether
        the packet was modified or corrupted during transfer.

        Example:

            LiDAR packet
                 ↓
             SHA-256
                 ↓
          integrity value
        """

        return hashlib.sha256(packet).hexdigest()

    # ========================================================
    # ENCRYPTION PLACEHOLDER
    # ========================================================

    def encrypt_packet(self, packet: bytes) -> str:
        """
        Prototype encryption interface.

        IMPORTANT:
        The final mission implementation should use the
        cryptographic architecture and algorithms approved by
        the mission/security requirements.

        This prototype uses Base64 only as an encoding step.
        Base64 IS NOT encryption.

        A real implementation should replace this method with
        an approved authenticated-encryption mechanism such as
        AES-GCM, with proper key management.
        """

        encoded = base64.b64encode(packet)

        return encoded.decode("utf-8")

    # ========================================================
    # COMPLETE DATA ACQUISITION PIPELINE
    # ========================================================

    def gather_measurement(self) -> dict:
        """
        Execute the complete LiDAR acquisition pipeline.

        Pipeline:

            LiDAR
              ↓
            Raw data
              ↓
            Conversion
              ↓
            Validation
              ↓
            Packet creation
              ↓
            Integrity hash
              ↓
            Encoding/encryption interface
              ↓
            OBC / cFS
        """

        raw_data = self.gather_raw_data()

        measurement = self.convert_measurement(raw_data)

        if not self.validate_measurement(measurement):

            raise ValueError(
                "Invalid LiDAR measurement."
            )

        packet = self.create_packet(measurement)

        integrity_hash = self.generate_integrity_hash(packet)

        encrypted_packet = self.encrypt_packet(packet)

        return {
            "measurement": measurement,
            "packet": packet,
            "integrity_hash": integrity_hash,
            "encrypted_packet": encrypted_packet,
        }

    # ========================================================
    # DISCONNECT
    # ========================================================

    def disconnect(self) -> None:
        """
        Close the LiDAR connection.
        """

        # =====================================================
        # REAL LIDAR HOOKUP
        # =====================================================
        #
        # When physical hardware is implemented, close the
        # serial/USB/SPI/I2C/Ethernet connection here.
        #
        # Example:
        #
        # self.device.close()
        # =====================================================

        self.connected = False

        print("[LiDAR] Sensor disconnected.")


# ============================================================
# TEST / SIMULATION
# ============================================================

if __name__ == "__main__":

    sensor = LidarSensor(simulation=True)

    try:

        sensor.connect()

        data = sensor.gather_measurement()

        measurement = data["measurement"]

        print("\n========== LIDAR TELEMETRY ==========")

        print(
            f"Distance: "
            f"{measurement.distance_m:.3f} m"
        )

        print(
            f"Distance: "
            f"{measurement.distance_cm:.2f} cm"
        )

        print(
            f"Signal Quality: "
            f"{measurement.quality}%"
        )

        print(
            f"Obstacle Detected: "
            f"{measurement.obstacle_detected}"
        )

        print(
            f"Signal Valid: "
            f"{measurement.signal_valid}"
        )

        print("\n========== PACKET ==========")

        print(
            data["packet"].decode("utf-8")
        )

        print("\n========== INTEGRITY HASH ==========")

        print(data["integrity_hash"])

        print("\n========== ENCODED DATA ==========")

        print(data["encrypted_packet"])

    finally:

        sensor.disconnect()
    # ============================================================
# DEMO / OBC INTERFACE
# ============================================================

def read_lidar() -> list:
    """
    Convenience interface for the OBC/CDH demonstration.

    This function provides a simple interface for demo.py and
    the OBC software layer.

    FUTURE:
        The LidarSensor object will connect directly to the
        physical LiDAR hardware when the sensor is selected
        and its driver/protocol is integrated.
    """

    sensor = LidarSensor(simulation=True)

    sensor.connect()

    data = sensor.gather_measurement()

    sensor.disconnect()

    measurement = data["measurement"]

    return [{
        "timestamp": measurement.timestamp,
        "distance_m": measurement.distance_m,
        "distance_cm": measurement.distance_cm,
        "quality": measurement.quality,
        "obstacle_detected": measurement.obstacle_detected,
        "signal_valid": measurement.signal_valid,
    }]