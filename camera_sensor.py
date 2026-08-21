"""
Camera Sensor Interface
-----------------------

Prototype camera interface for the L'Base: Erebus rover.

Current mode:
    Simulated camera frames

Future mode:
    Physical camera connected to the OBC through the selected
    hardware interface.
"""

from dataclasses import dataclass
import time
import hashlib
import numpy as np
import cv2
import json


# ============================================================
# STANDARDIZED CAMERA DATA STRUCTURE
# ============================================================

@dataclass
class CameraFrame:
    """
    Standardized camera frame used by the CDH software.
    """

    timestamp: float
    frame_id: int

    width: int
    height: int

    image_format: str

    image_data: bytes

    quality: int
    signal_valid: bool


# ============================================================
# CAMERA SENSOR
# ============================================================

class CameraSensor:

    def __init__(self, simulation: bool = True):
        """
        Initialize the camera interface.
        """

        self.simulation = simulation
        self.connected = False

        self.frame_id = 0

        self.width = 1920
        self.height = 1080
        self.image_format = "JPEG"

        self.device = None

    # ========================================================
    # CONNECTION
    # ========================================================

    def connect(self) -> None:
        """
        Establish communication with the camera.
        """

        if self.simulation:

            print(
                "[Camera] Connecting to simulated camera..."
            )

        else:

            print(
                "[Camera] Connecting to physical camera..."
            )

            raise NotImplementedError(
                "Physical camera interface has not been implemented."
            )

        self.connected = True

        print(
            "[Camera] Camera connected."
        )

    # ========================================================
    # RAW FRAME ACQUISITION
    # ========================================================

    def capture_raw_frame(self) -> dict:
        """
        Acquire a raw camera frame.
        """

        if not self.connected:

            raise RuntimeError(
                "Camera is not connected."
            )

        if self.simulation:

            self.frame_id += 1

            simulated_image_data = (
                f"SIMULATED_CAMERA_FRAME_{self.frame_id}"
            ).encode("utf-8")

            return {
                "timestamp": time.time(),
                "frame_id": self.frame_id,
                "width": self.width,
                "height": self.height,
                "image_format": self.image_format,
                "image_data": simulated_image_data,
                "quality": 100,
            }

        else:

            raise NotImplementedError(
                "Physical camera capture has not been implemented."
            )

    # ========================================================
    # FRAME CONVERSION
    # ========================================================

    def convert_frame(self, raw_frame):
        """
        Convert a raw camera frame into a standardized format.
        """

        # Simulation currently uses placeholder bytes.
        if isinstance(raw_frame, bytes):

            return raw_frame

        # Physical camera / NumPy image path.
        rgb_frame = cv2.cvtColor(
            raw_frame,
            cv2.COLOR_BGR2RGB
        )

        standardized_frame = cv2.resize(
            rgb_frame,
            (640, 480)
        )

        normalized_frame = (
            standardized_frame.astype("float32") / 255.0
        )

        return normalized_frame

    # ========================================================
    # FRAME VALIDATION
    # ========================================================

    def validate_frame(self, frame) -> bool:
        """
        Validate a camera frame.
        """

        # Current simulated camera uses bytes.
        if isinstance(frame, bytes):

            return len(frame) > 0

        if frame is None:

            print(
                "[Camera] Validation failed: frame is None."
            )

            return False

        if frame.size == 0:

            print(
                "[Camera] Validation failed: empty frame."
            )

            return False

        expected_height = 480
        expected_width = 640
        expected_channels = 3

        if len(frame.shape) != 3:

            print(
                "[Camera] Validation failed: "
                "invalid frame dimensions."
            )

            return False

        height, width, channels = frame.shape

        if (
            height != expected_height
            or width != expected_width
            or channels != expected_channels
        ):

            print(
                "[Camera] Validation failed: "
                f"expected (480, 640, 3), "
                f"received {frame.shape}."
            )

            return False

        if not np.isfinite(frame).all():

            print(
                "[Camera] Validation failed: "
                "frame contains NaN or infinite values."
            )

            return False

        minimum_pixel = frame.min()
        maximum_pixel = frame.max()

        if minimum_pixel < 0.0 or maximum_pixel > 1.0:

            print(
                "[Camera] Validation failed: "
                "pixel values outside normalized range."
            )

            return False

        print(
            "[Camera] Frame validation successful."
        )

        return True

    # ========================================================
    # METADATA PACKET CREATION
    # ========================================================

    def create_metadata_packet(
        self,
        frame,
        raw_data: dict
    ) -> dict:
        """
        Create standardized camera metadata.
        """

        if isinstance(frame, bytes):

            frame_size_bytes = len(frame)

            # Simulated bytes do not contain an actual NumPy
            # image shape, so use the configured camera values.
            frame_height = self.height
            frame_width = self.width
            color_channels = 3

            data_type = "SIMULATED_BYTES"

        else:

            frame_height = frame.shape[0]
            frame_width = frame.shape[1]
            color_channels = frame.shape[2]

            frame_size_bytes = frame.nbytes

            data_type = str(frame.dtype)

        return {
            "source": "CAMERA",

            "sensor_type": "OPTICAL_CAMERA",

            "timestamp":
                raw_data["timestamp"],

            "frame_id":
                raw_data["frame_id"],

            "height":
                frame_height,

            "width":
                frame_width,

            "channels":
                color_channels,

            "frame_size_bytes":
                frame_size_bytes,

            "data_type":
                data_type,

            "conversion_status":
                "SUCCESS",

            "validation_status":
                "VALID",

            "destination":
                "OBC_CFS_AI_PIPELINE"
        }

    # ========================================================
    # DATA INTEGRITY
    # ========================================================

    def generate_integrity_hash(
        self,
        metadata_packet: dict
    ) -> str:
        """
        Generate a SHA-256 integrity hash.
        """

        serialized_packet = json.dumps(
            metadata_packet,
            sort_keys=True
        ).encode("utf-8")

        return hashlib.sha256(
            serialized_packet
        ).hexdigest()

    # ========================================================
    # COMPLETE CAMERA ACQUISITION PIPELINE
    # ========================================================

    def gather_frame(self) -> dict:
        """
        Execute the complete camera acquisition and processing
        pipeline.

        Output is intentionally compatible with the existing
        OBC / cFS / AI interface.
        """

        # ========================================================
        # STEP 1: CAPTURE RAW FRAME
        # ========================================================

        raw_data = self.capture_raw_frame()

        # ========================================================
        # STEP 2: EXTRACT RAW IMAGE DATA
        # ========================================================

        raw_frame = raw_data["image_data"]

        # ========================================================
        # STEP 3: CONVERT FRAME
        # ========================================================

        converted_frame = self.convert_frame(
            raw_frame
        )

        # ========================================================
        # STEP 4: VALIDATE FRAME
        # ========================================================

        if not self.validate_frame(
            converted_frame
        ):

            raise ValueError(
                "Camera frame failed validation."
            )

        # ========================================================
        # STEP 5: CAMERA DIMENSIONS
        # ========================================================
        #
        # The simulated camera uses byte data, so there is no
        # NumPy shape to extract. Use the configured camera
        # dimensions for the external telemetry interface.
        #
        # The AI processor expects:
        #
        #     width
        #     height
        #     channels
        #
        # ========================================================

        if isinstance(converted_frame, bytes):

            output_width = self.width
            output_height = self.height
            output_channels = 3

        else:

            output_height = converted_frame.shape[0]
            output_width = converted_frame.shape[1]
            output_channels = converted_frame.shape[2]

        # ========================================================
        # STEP 6: CREATE METADATA PACKET
        # ========================================================

        metadata_packet = self.create_metadata_packet(
            converted_frame,
            raw_data
        )

        # ========================================================
        # STEP 7: ENSURE METADATA MATCHES AI INTERFACE
        # ========================================================

        metadata_packet["width"] = output_width
        metadata_packet["height"] = output_height
        metadata_packet["channels"] = output_channels

        # ========================================================
        # STEP 8: GENERATE INTEGRITY HASH
        # ========================================================

        integrity_hash = self.generate_integrity_hash(
            metadata_packet
        )

        metadata_packet["integrity_hash"] = (
            integrity_hash
        )

        # ========================================================
        # STEP 9: RETURN STANDARDIZED CAMERA DATA
        # ========================================================
        #
        # These top-level fields are required by the existing
        # AIProcessor.receive_camera_data() interface.
        #
        # DO NOT rename these fields.
        #
        # ========================================================

        return {
            "timestamp":
                raw_data["timestamp"],

            "frame_id":
                raw_data["frame_id"],

            "width":
                output_width,

            "height":
                output_height,

            "channels":
                output_channels,

            "frame_data":
                converted_frame,

            # Keep "frame" for compatibility with the existing
            # OBC/cFS camera representation.
            "frame":
                converted_frame,

            "metadata":
                metadata_packet,

            "integrity_hash":
                integrity_hash,

            "quality":
                raw_data["quality"],

            "signal_valid":
                True,
        }

    # ========================================================
    # DISCONNECT
    # ========================================================

    def disconnect(self) -> None:
        """
        Disconnect from the camera.
        """

        if not self.connected:

            print(
                "[Camera] No active camera connection."
            )

            return

        if self.simulation:

            print(
                "[Camera] Disconnecting simulated camera..."
            )

        else:

            print(
                "[Camera] Disconnecting physical camera..."
            )

            # Future physical camera cleanup:
            #
            # if self.device is not None:
            #     self.device.close()
            #     self.device = None

        self.connected = False

        print(
            "[Camera] Camera disconnected."
        )


# ============================================================
# TEST / SIMULATION
# ============================================================

if __name__ == "__main__":

    camera = CameraSensor(
        simulation=True
    )

    try:

        camera.connect()

        data = camera.gather_frame()

        print(
            "\n========== CAMERA TELEMETRY =========="
        )

        print(data)

    finally:

        camera.disconnect()