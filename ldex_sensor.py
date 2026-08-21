"""
LDEX Sensor Interface
L'Base: Erebus CDH Subsystem

Prototype interface for the rover's Lunar Dust Experiment
science instrument.

Data flow:

    LDEX Instrument
          ↓
    Raw dust measurements
          ↓
    Conversion / calibration
          ↓
    LDEXMeasurement
          ↓
    Validation
          ↓
    Structured science record
          ↓
    Binary encoding
          ↓
    Integrity verification
          ↓
    OBC / cFS / CDH
          ↓
    Onboard Storage
          ↓
    F' / Telecommunications

CURRENT STATUS:
Simulated instrument data.

FUTURE HARDWARE INTEGRATION:
Replace simulated acquisition with the physical LDEX
communication protocol and measurement format.
"""

from dataclasses import dataclass
import random
import time
import struct
import hashlib
import math


# ============================================================
# STANDARDIZED LDEX DATA STRUCTURE
# ============================================================

@dataclass
class LDEXMeasurement:
    """
    Standardized lunar dust measurement.

    Current fields are prototype placeholders.

    The final field definitions should be updated according
    to the selected instrument's actual science and telemetry
    specifications.
    """

    timestamp: float
    dust_count: int
    impact_rate: float
    particle_mass: float
    quality: int
    signal_valid: bool


# ============================================================
# LDEX SENSOR
# ============================================================

class LDEXSensor:

    def __init__(
        self,
        simulation: bool = True
    ):
        """
        Initialize the LDEX instrument interface.

        simulation=True:
            Generate simulated lunar dust measurements.

        simulation=False:
            Connect to the physical instrument.
        """

        self.simulation = simulation
        self.connected = False

        # Prototype measurement constraints.
        # Replace with actual instrument specifications.

        self.min_impact_rate = 0.0
        self.max_impact_rate = 10000.0

        self.min_particle_mass = 0.0
        self.max_particle_mass = 1.0

        self.min_quality = 50


    # ========================================================
    # CONNECTION
    # ========================================================

    def connect(self) -> None:
        """
        Establish communication with the LDEX instrument.
        """

        if self.simulation:

            print(
                "[LDEX] Connecting to simulated "
                "dust instrument..."
            )

        else:

            print(
                "[LDEX] Connecting to physical "
                "dust instrument..."
            )

            # REAL HARDWARE HOOK:
            #
            # self.device = LDEXHardware(...)
            # self.device.connect()

        self.connected = True

        print("[LDEX] Instrument connected.")


    # ========================================================
    # RAW DATA ACQUISITION
    # ========================================================

    def gather_raw_data(self) -> dict:
        """
        Acquire raw lunar dust measurements.
        """

        if not self.connected:

            raise RuntimeError(
                "LDEX instrument is not connected."
            )

        if self.simulation:

            raw_dust_count = random.randint(
                0,
                500
            )

            raw_impact_rate = round(
                random.uniform(
                    0.0,
                    100.0
                ),
                4
            )

            raw_particle_mass = round(
                random.uniform(
                    0.000001,
                    0.01
                ),
                8
            )

            raw_quality = random.randint(
                80,
                100
            )

        else:

            raise NotImplementedError(
                "Physical LDEX interface has not been "
                "implemented."
            )

        return {
            "timestamp": time.time(),

            "raw_dust_count":
                raw_dust_count,

            "raw_impact_rate":
                raw_impact_rate,

            "raw_particle_mass":
                raw_particle_mass,

            "raw_quality":
                raw_quality,
        }


    # ========================================================
    # DATA CONVERSION
    # ========================================================

    def convert_measurement(
        self,
        raw_data: dict
    ) -> LDEXMeasurement:
        """
        Convert raw instrument data into standardized
        lunar dust science measurements.
        """

        dust_count = int(
            raw_data["raw_dust_count"]
        )

        impact_rate = float(
            raw_data["raw_impact_rate"]
        )

        particle_mass = float(
            raw_data["raw_particle_mass"]
        )

        quality = int(
            raw_data["raw_quality"]
        )

        signal_valid = (
            self.min_impact_rate
            <= impact_rate
            <= self.max_impact_rate

            and

            self.min_particle_mass
            <= particle_mass
            <= self.max_particle_mass
        )

        return LDEXMeasurement(
            timestamp=raw_data["timestamp"],

            dust_count=dust_count,

            impact_rate=impact_rate,

            particle_mass=particle_mass,

            quality=quality,

            signal_valid=signal_valid,
        )


    # ========================================================
    # VALIDATION
    # ========================================================

    def validate_measurement(
        self,
        measurement: LDEXMeasurement
    ) -> bool:
        """
        Validate the measurement before forwarding it into
        the CDH science-data pipeline.
        """

        if not measurement.signal_valid:
            return False

        if measurement.quality < self.min_quality:
            return False

        if measurement.dust_count < 0:
            return False

        if not math.isfinite(
            measurement.impact_rate
        ):
            return False

        if not math.isfinite(
            measurement.particle_mass
        ):
            return False

        return True


    # ========================================================
    # SCIENCE RECORD
    # ========================================================

    def create_science_record(
        self,
        measurement: LDEXMeasurement
    ) -> dict:
        """
        Create a structured science record representing
        the lunar dust measurement.
        """

        return {
            "instrument": "LDEX",

            "data_type":
                "SCIENCE_MEASUREMENT",

            "timestamp":
                measurement.timestamp,

            "fields": {
                "dust_count":
                    measurement.dust_count,

                "impact_rate":
                    measurement.impact_rate,

                "particle_mass":
                    measurement.particle_mass,

                "quality":
                    measurement.quality,

                "signal_valid":
                    measurement.signal_valid,
            }
        }


    # ========================================================
    # BINARY ENCODING
    # ========================================================

    def encode_record(
        self,
        measurement: LDEXMeasurement
    ) -> bytes:
        """
        Encode the measurement into a fixed binary format.

        Binary format:

            >   Big-endian byte order
            d   Timestamp: float64
            I   Dust count: uint32
            d   Impact rate: float64
            d   Particle mass: float64
            B   Quality: uint8
            ?   Signal valid: boolean
        """

        return struct.pack(
            ">dIddB?",

            measurement.timestamp,

            measurement.dust_count,

            measurement.impact_rate,

            measurement.particle_mass,

            measurement.quality,

            measurement.signal_valid
        )


    # ========================================================
    # SCIENCE PACKET
    # ========================================================

    def create_packet(
        self,
        measurement: LDEXMeasurement
    ) -> dict:
        """
        Create the science packet forwarded toward the OBC.
        """

        payload = self.encode_record(
            measurement
        )

        return {
            "instrument": "LDEX",

            "packet_type":
                "SCIENCE_DATA",

            "timestamp":
                measurement.timestamp,

            "payload":
                payload,

            "payload_length":
                len(payload),
        }


    # ========================================================
    # DATA INTEGRITY
    # ========================================================

    def generate_integrity_hash(
        self,
        payload: bytes
    ) -> str:
        """
        Generate SHA-256 integrity verification.

        This does NOT encrypt the payload.
        """

        return hashlib.sha256(
            payload
        ).hexdigest()


    # ========================================================
    # COMPLETE ACQUISITION PIPELINE
    # ========================================================

    def gather_measurement(self) -> dict:
        """
        Execute the complete LDEX science-data pipeline.
        """

        raw_data = self.gather_raw_data()

        measurement = self.convert_measurement(
            raw_data
        )

        if not self.validate_measurement(
            measurement
        ):

            raise ValueError(
                "Invalid LDEX measurement."
            )

        science_record = self.create_science_record(
            measurement
        )

        packet = self.create_packet(
            measurement
        )

        integrity_hash = (
            self.generate_integrity_hash(
                packet["payload"]
            )
        )

        return {
            "measurement":
                measurement,

            "science_record":
                science_record,

            "packet":
                packet,

            "integrity_hash":
                integrity_hash,
        }


    # ========================================================
    # DISCONNECT
    # ========================================================

    def disconnect(self) -> None:
        """
        Close the LDEX instrument connection.
        """

        self.connected = False

        print(
            "[LDEX] Instrument disconnected."
        )


# ============================================================
# DEMO.PY INTERFACE
# ============================================================

def read_ldex() -> dict:
    """
    Convenience interface for the CDH demonstration.

    Data flow:

        LDEX
          ↓
        read_ldex()
          ↓
        LDEXSensor
          ↓
        Science measurement
          ↓
        OBC / cFS / CDH
    """

    sensor = LDEXSensor(
        simulation=True
    )

    try:

        sensor.connect()

        data = sensor.gather_measurement()

        return data

    finally:

        sensor.disconnect()


# ============================================================
# TEST / DEVELOPMENT ENTRY POINT
# ============================================================

if __name__ == "__main__":

    sensor = LDEXSensor(
        simulation=True
    )

    try:

        sensor.connect()

        data = sensor.gather_measurement()

        measurement = data[
            "measurement"
        ]

        print(
            "\n========== LDEX SCIENCE DATA =========="
        )

        print(
            f"Dust Count: "
            f"{measurement.dust_count}"
        )

        print(
            f"Impact Rate: "
            f"{measurement.impact_rate}"
        )

        print(
            f"Particle Mass: "
            f"{measurement.particle_mass}"
        )

        print(
            f"Quality: "
            f"{measurement.quality}%"
        )

        print(
            f"Signal Valid: "
            f"{measurement.signal_valid}"
        )

        print(
            "\n========== SCIENCE RECORD =========="
        )

        print(
            data["science_record"]
        )

        print(
            "\n========== BINARY PAYLOAD =========="
        )

        print(
            data["packet"]["payload"]
        )

        print(
            "\n========== INTEGRITY HASH =========="
        )

        print(
            data["integrity_hash"]
        )

    finally:

        sensor.disconnect()