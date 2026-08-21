"""
RAD Sensor Interface
L'Base: Erebus CDH Subsystem

Prototype interface for the rover's radiation science instrument.

Data flow:

RAD Instrument
      ↓
Raw detector measurements
      ↓
Conversion / calibration
      ↓
RADMeasurement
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
    Replace the simulated acquisition section with the
    communication protocol and measurement format provided
    by the selected physical RAD instrument.
"""

from dataclasses import dataclass
import random
import time
import struct
import hashlib
import math


# ============================================================
# STANDARDIZED RAD DATA STRUCTURE
# ============================================================

@dataclass
class RADMeasurement:
    """
    Standardized radiation measurement.

    Current fields are prototype placeholders and should be
    updated when the final RAD instrument and its measurement
    specifications are selected.
    """

    timestamp: float

    particle_count: int

    dose_rate: float

    accumulated_dose: float

    quality: int

    signal_valid: bool


# ============================================================
# RAD SENSOR
# ============================================================

class RADSensor:

    def __init__(self, simulation: bool = True):
        """
        Initialize the RAD instrument interface.

        simulation=True:
            Generate simulated radiation measurements.

        simulation=False:
            Connect to the physical RAD instrument.
        """

        self.simulation = simulation

        self.connected = False

        self.accumulated_dose = 0.0

        # ----------------------------------------------------
        # Prototype measurement limits.
        #
        # Replace with limits from the selected instrument.
        # ----------------------------------------------------

        self.min_dose_rate = 0.0

        self.max_dose_rate = 100.0

        self.min_quality = 50


    # ========================================================
    # CONNECTION
    # ========================================================

    def connect(self) -> None:
        """
        Establish communication with the RAD instrument.
        """

        if self.connected:
            return

        if self.simulation:

            print(
                "[RAD] Connecting to simulated "
                "radiation instrument..."
            )

        else:

            print(
                "[RAD] Connecting to physical "
                "radiation instrument..."
            )

            # =================================================
            # REAL RAD HARDWARE HOOK
            # =================================================
            #
            # Replace this section once the final instrument
            # and hardware communication interface are known.
            #
            # Possible interfaces:
            #
            # UART
            # USB
            # SPI
            # I2C
            # Ethernet
            #
            # Example:
            #
            # self.device = RADHardwareInterface(...)
            # self.device.connect()
            #
            # =================================================

            raise NotImplementedError(
                "Physical RAD interface has not been implemented."
            )

        self.connected = True

        print(
            "[RAD] Instrument connected."
        )


    # ========================================================
    # RAW DATA ACQUISITION
    # ========================================================

    def gather_raw_data(self) -> dict:
        """
        Acquire raw radiation measurements.

        Current simulation represents detector output.

        Future implementation should read actual detector
        counts or measurement packets from the physical
        instrument.
        """

        if not self.connected:

            raise RuntimeError(
                "RAD instrument is not connected."
            )

        if self.simulation:

            raw_particle_count = random.randint(
                0,
                1000
            )

            raw_dose_rate = round(
                random.uniform(
                    0.01,
                    10.0
                ),
                4
            )

            raw_quality = random.randint(
                80,
                100
            )

        else:

            # =================================================
            # REAL RAD DATA ACQUISITION
            # =================================================
            #
            # Example:
            #
            # raw_packet = self.device.read()
            #
            # raw_particle_count = parse_counts(raw_packet)
            #
            # raw_dose_rate = parse_dose(raw_packet)
            #
            # raw_quality = parse_quality(raw_packet)
            #
            # The implementation depends on the instrument's
            # actual telemetry protocol.
            # =================================================

            raise NotImplementedError(
                "Physical RAD interface has not been implemented."
            )

        return {
            "timestamp":
                time.time(),

            "raw_particle_count":
                raw_particle_count,

            "raw_dose_rate":
                raw_dose_rate,

            "raw_quality":
                raw_quality,
        }


    # ========================================================
    # DATA CONVERSION
    # ========================================================

    def convert_measurement(
        self,
        raw_data: dict
    ) -> RADMeasurement:
        """
        Convert raw instrument output into standardized
        engineering/science measurements.

        CURRENT PROTOTYPE:
            raw_dose_rate is treated directly as dose rate.

        FUTURE IMPLEMENTATION:
            Apply the calibration equations supplied by the
            selected RAD instrument.
        """

        particle_count = int(
            raw_data["raw_particle_count"]
        )

        dose_rate = float(
            raw_data["raw_dose_rate"]
        )

        quality = int(
            raw_data["raw_quality"]
        )

        # ----------------------------------------------------
        # Accumulated dose
        #
        # Prototype approximation.
        #
        # A real implementation should use actual elapsed
        # measurement time and mission-approved units.
        # ----------------------------------------------------

        sample_interval_seconds = 1.0

        self.accumulated_dose += (
            dose_rate *
            sample_interval_seconds
        )

        signal_valid = (
            self.min_dose_rate
            <= dose_rate
            <= self.max_dose_rate
        )

        return RADMeasurement(

            timestamp=
                raw_data["timestamp"],

            particle_count=
                particle_count,

            dose_rate=
                dose_rate,

            accumulated_dose=
                round(
                    self.accumulated_dose,
                    6
                ),

            quality=
                quality,

            signal_valid=
                signal_valid,
        )


    # ========================================================
    # VALIDATION
    # ========================================================

    def validate_measurement(
        self,
        measurement: RADMeasurement
    ) -> bool:
        """
        Validate a radiation measurement before forwarding it
        into the CDH science-data pipeline.
        """

        if not measurement.signal_valid:

            print(
                "[RAD] Validation failed: "
                "signal invalid."
            )

            return False

        if measurement.quality < self.min_quality:

            print(
                "[RAD] Validation failed: "
                "quality below threshold."
            )

            return False

        if measurement.particle_count < 0:

            print(
                "[RAD] Validation failed: "
                "negative particle count."
            )

            return False

        if not math.isfinite(
            measurement.dose_rate
        ):

            print(
                "[RAD] Validation failed: "
                "invalid dose rate."
            )

            return False

        if not math.isfinite(
            measurement.accumulated_dose
        ):

            print(
                "[RAD] Validation failed: "
                "invalid accumulated dose."
            )

            return False

        return True


    # ========================================================
    # SCIENCE RECORD
    # ========================================================

    def create_science_record(
        self,
        measurement: RADMeasurement
    ) -> dict:
        """
        Create a structured science record.

        This provides a readable logical representation of
        the measurement before binary encoding.
        """

        return {

            "instrument":
                "RAD",

            "data_type":
                "SCIENCE_MEASUREMENT",

            "timestamp":
                measurement.timestamp,

            "fields": {

                "particle_count":
                    measurement.particle_count,

                "dose_rate":
                    measurement.dose_rate,

                "accumulated_dose":
                    measurement.accumulated_dose,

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
        measurement: RADMeasurement
    ) -> bytes:
        """
        Encode the measurement into a fixed binary format.

        Binary format:

            >   Big-endian byte order
            d   Timestamp: float64
            I   Particle count: uint32
            d   Dose rate: float64
            d   Accumulated dose: float64
            B   Quality: uint8
            ?   Signal valid: boolean

        The exact final packet definition should eventually
        match the flight software and telemetry architecture.
        """

        return struct.pack(

            ">dIddB?",

            measurement.timestamp,

            measurement.particle_count,

            measurement.dose_rate,

            measurement.accumulated_dose,

            measurement.quality,

            measurement.signal_valid
        )


    # ========================================================
    # SCIENCE PACKET
    # ========================================================

    def create_packet(
        self,
        measurement: RADMeasurement
    ) -> dict:
        """
        Create the science packet forwarded toward the OBC.

        The binary payload is kept separate from its metadata.
        """

        payload = self.encode_record(
            measurement
        )

        return {

            "instrument":
                "RAD",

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
        Generate a SHA-256 integrity hash.

        NOTE:
            This provides integrity verification.
            It does NOT encrypt the science data.
        """

        return hashlib.sha256(
            payload
        ).hexdigest()


    # ========================================================
    # COMPLETE ACQUISITION PIPELINE
    # ========================================================

    def gather_measurement(self) -> dict:
        """
        Execute the complete RAD science-data pipeline.
        """

        # ----------------------------------------------------
        # STEP 1: Acquire raw measurement
        # ----------------------------------------------------

        raw_data = self.gather_raw_data()

        # ----------------------------------------------------
        # STEP 2: Convert measurement
        # ----------------------------------------------------

        measurement = self.convert_measurement(
            raw_data
        )

        # ----------------------------------------------------
        # STEP 3: Validate measurement
        # ----------------------------------------------------

        if not self.validate_measurement(
            measurement
        ):

            raise ValueError(
                "Invalid RAD measurement."
            )

        # ----------------------------------------------------
        # STEP 4: Create science record
        # ----------------------------------------------------

        science_record = self.create_science_record(
            measurement
        )

        # ----------------------------------------------------
        # STEP 5: Create binary packet
        # ----------------------------------------------------

        packet = self.create_packet(
            measurement
        )

        # ----------------------------------------------------
        # STEP 6: Generate integrity hash
        # ----------------------------------------------------

        integrity_hash = (
            self.generate_integrity_hash(
                packet["payload"]
            )
        )

        # ----------------------------------------------------
        # STEP 7: Return standardized result
        # ----------------------------------------------------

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
        Close the RAD instrument connection.
        """

        if not self.connected:

            print(
                "[RAD] No active RAD connection."
            )

            return

        if self.simulation:

            print(
                "[RAD] Disconnecting simulated "
                "radiation instrument..."
            )

        else:

            print(
                "[RAD] Disconnecting physical "
                "radiation instrument..."
            )

            # Future hardware cleanup:
            #
            # if self.device is not None:
            #     self.device.close()
            #     self.device = None

        self.connected = False

        print(
            "[RAD] Instrument disconnected."
        )


# ============================================================
# RAD → OBC CONVENIENCE INTERFACE
# ============================================================

def read_rad() -> dict:
    """
    Collect one complete RAD science measurement.

    Data flow:

        RAD Instrument
            ↓
        RADSensor
            ↓
        Standardized science record
            ↓
        Binary payload + integrity hash
            ↓
        OBC / cFS
    """

    sensor = RADSensor(
        simulation=True
    )

    try:

        sensor.connect()

        data = sensor.gather_measurement()

        print(
            "[OBC] Received RAD science measurement."
        )

        return data

    finally:

        sensor.disconnect()


# ============================================================
# TEST / DEVELOPMENT ENTRY POINT
# ============================================================

if __name__ == "__main__":

    sensor = RADSensor(
        simulation=True
    )

    try:

        sensor.connect()

        data = sensor.gather_measurement()

        measurement = data["measurement"]

        print(
            "\n========== RAD SCIENCE DATA =========="
        )

        print(
            f"Particle Count: "
            f"{measurement.particle_count}"
        )

        print(
            f"Dose Rate: "
            f"{measurement.dose_rate}"
        )

        print(
            f"Accumulated Dose: "
            f"{measurement.accumulated_dose}"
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