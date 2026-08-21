"""
AI Processor Interface
L'Base: Erebus CDH Subsystem

Hardware architecture:

    Science Instruments
        |
        +---- LiDAR ----+
        |               |
        +---- Camera ---+
                        |
                       OBC
                        |
                       cFS
                        |
              NVIDIA Jetson Orin NX
                        |
                 AI Processing
                        |
                       OBC
                        |
                    NASA F'
                        |
              Telecommunications

CURRENT STATUS:
    - LiDAR processing is simulated.
    - Camera processing is simulated.
    - AI processing is performed through Python.
    - NVIDIA Jetson Orin NX is represented as the target
      processing hardware.

IMPORTANT:
    LiDAR and Camera are primary instruments.
    AI processing is secondary and provides derived products
    such as obstacle detection, image classification, and
    navigation support.

FUTURE HARDWARE INTEGRATION:
    - Replace simulated LiDAR input with physical LiDAR data.
    - Replace simulated camera input with physical camera frames.
    - Replace Python analysis with Jetson GPU/TensorRT inference.
    - Connect the OBC/cFS interfaces to the actual hardware.
"""

import math
import json
import hashlib

from dataclasses import dataclass
from typing import List, Optional


# ============================================================
# LIDAR DATA STRUCTURE
# ============================================================

@dataclass
class LidarPoint:
    """
    Internal LiDAR point representation.

    x, y, z:
        Cartesian position of the point in meters.

    intensity:
        Normalized LiDAR return strength from 0.0 to 1.0.
    """

    x: float
    y: float
    z: float
    intensity: float


# ============================================================
# CAMERA DATA STRUCTURE
# ============================================================

@dataclass
class CameraFrame:
    """
    Internal camera representation.

    frame_data:
        Image/frame data.

        In the current prototype this may be:
            - bytes
            - NumPy array
            - encoded JPEG/PNG data
            - another image representation

    timestamp:
        Camera acquisition timestamp.

    width:
        Image width in pixels.

    height:
        Image height in pixels.

    channels:
        Number of image channels.
        Typical RGB image = 3.
    """

    timestamp: float
    width: int
    height: int
    channels: int
    frame_data: object


# ============================================================
# AI PROCESSOR
# ============================================================

class AIProcessor:
    """
    Interface for the NVIDIA Jetson Orin NX AI processor.

    The OBC/cFS layer provides standardized instrument data.

    Supported inputs:

        LiDAR
            ↓
        Camera
            ↓
        AI Processor

    Current processing:

        LiDAR:
            - Distance statistics
            - Minimum range
            - Maximum range
            - Basic obstacle detection

        Camera:
            - Frame validation
            - Resolution analysis
            - Basic image availability status

    Future processing:

        - Object detection
        - Terrain classification
        - Hazard detection
        - Semantic segmentation
        - LiDAR/camera sensor fusion
        - Neural-network inference
        - PyTorch
        - ONNX
        - TensorRT
        - Autonomous navigation recommendations
    """

    def __init__(self):

        self.processor_name = (
            "NVIDIA Jetson Orin NX"
        )

        self.active = True

    # ========================================================
    # LIDAR
    # ========================================================

    def receive_lidar_data(
        self,
        measurements
    ):
        """
        Receive LiDAR measurements from OBC/cFS.

        Expected measurement:

            {
                "timestamp": ...,
                "distance_m": 25.628,
                "distance_cm": 2562.8,
                "quality": 87,
                "obstacle_detected": False,
                "signal_valid": True
            }

        Current prototype:

            distance_m -> x
            y = 0
            z = 0

        Future physical LiDAR:

            range
            azimuth
            elevation

            ↓

            x = r * cos(elevation) * cos(azimuth)
            y = r * cos(elevation) * sin(azimuth)
            z = r * sin(elevation)
        """

        if not measurements:

            raise ValueError(
                "No LiDAR data received."
            )

        print(
            f"[AI] Received {len(measurements)} "
            f"LiDAR measurements from OBC/cFS."
        )

        converted_points = []

        for measurement in measurements:

            if not isinstance(
                measurement,
                dict
            ):

                raise TypeError(
                    "Expected LiDAR telemetry "
                    "as a dictionary."
                )

            # ------------------------------------------------
            # Distance
            # ------------------------------------------------

            if "distance_m" not in measurement:

                raise ValueError(
                    "LiDAR measurement is missing "
                    "'distance_m'."
                )

            signal_valid = measurement.get(
                "signal_valid",
                True
            )

            if not signal_valid:

                print(
                    "[AI] Invalid LiDAR signal; "
                    "measurement skipped."
                )

                continue

            try:

                distance = float(
                    measurement["distance_m"]
                )

            except (
                TypeError,
                ValueError
            ):

                raise ValueError(
                    "Invalid LiDAR distance value."
                )

            if not math.isfinite(distance):

                raise ValueError(
                    "LiDAR distance must be finite."
                )

            if distance < 0:

                raise ValueError(
                    "LiDAR distance cannot be negative."
                )

            # ------------------------------------------------
            # Signal quality → intensity
            # ------------------------------------------------

            try:

                quality = float(
                    measurement.get(
                        "quality",
                        0
                    )
                )

            except (
                TypeError,
                ValueError
            ):

                quality = 0.0

            intensity = max(
                0.0,
                min(
                    quality / 100.0,
                    1.0
                )
            )

            # ------------------------------------------------
            # Convert LiDAR measurement
            # ------------------------------------------------

            point = LidarPoint(
                x=distance,
                y=0.0,
                z=0.0,
                intensity=intensity
            )

            converted_points.append(
                point
            )

        if not converted_points:

            raise ValueError(
                "No valid LiDAR measurements "
                "available for processing."
            )

        print(
            f"[AI] Converted "
            f"{len(converted_points)} "
            f"measurements into LidarPoint data."
        )

        return self.process_lidar(
            converted_points
        )

    # ========================================================
    # LIDAR PROCESSING
    # ========================================================

    def process_lidar(
        self,
        points: List[LidarPoint]
    ):
        """
        Perform geometric analysis on LiDAR points.

        Current processing:

            - Euclidean distance
            - Average distance
            - Minimum distance
            - Maximum distance
            - Obstacle detection

        Future:

            - Point-cloud preprocessing
            - Terrain classification
            - Neural-network inference
            - Sensor fusion
        """

        if not points:

            raise ValueError(
                "Cannot process empty LiDAR point cloud."
            )

        distances = []

        for point in points:

            distance = math.sqrt(
                point.x ** 2
                + point.y ** 2
                + point.z ** 2
            )

            distances.append(
                distance
            )

        average_distance = (
            sum(distances)
            / len(distances)
        )

        minimum_distance = min(
            distances
        )

        maximum_distance = max(
            distances
        )

        statistics = {

            "point_count":
                len(points),

            "average_distance_m":
                round(
                    average_distance,
                    3
                ),

            "minimum_distance_m":
                round(
                    minimum_distance,
                    3
                ),

            "maximum_distance_m":
                round(
                    maximum_distance,
                    3
                ),
        }

        return self.run_navigation_analysis(
            points,
            statistics
        )

    # ========================================================
    # LIDAR NAVIGATION ANALYSIS
    # ========================================================

    def run_navigation_analysis(
        self,
        points: List[LidarPoint],
        lidar_statistics: dict
    ):
        """
        Perform basic LiDAR obstacle analysis.

        Current prototype:

            distance < 1.0 m
                →
            obstacle detected

        This threshold is a placeholder and should eventually
        be derived from mission/navigation requirements.
        """

        obstacle_distance_threshold = 1.0

        obstacles = []

        for point in points:

            distance = math.sqrt(
                point.x ** 2
                + point.y ** 2
                + point.z ** 2
            )

            if (
                distance
                < obstacle_distance_threshold
            ):

                obstacles.append(
                    point
                )

        if obstacles:

            navigation_status = (
                "OBSTACLE_DETECTED"
            )

        else:

            navigation_status = (
                "PATH_CLEAR"
            )

        result = {

            **lidar_statistics,

            "obstacle_count":
                len(obstacles),

            "navigation_status":
                navigation_status,
        }

        return self.generate_lidar_output(
            result
        )

    # ========================================================
    # LIDAR AI OUTPUT
    # ========================================================

    def generate_lidar_output(
        self,
        result: dict
    ):
        """
        Generate compact LiDAR AI results.

        The full LiDAR data remains associated with the
        science instrument data stream.

        AI output contains only derived information needed
        by the CDH/navigation system.
        """

        return {

            "processor":
                self.processor_name,

            "instrument":
                "LIDAR",

            "status":
                "SUCCESS",

            "analysis":
                result,
        }

    # ========================================================
    # CAMERA
    # ========================================================

    def receive_camera_data(
        self,
        camera_data: dict
    ):
        """
        Receive camera data from OBC/cFS.

        Expected structure:

            {
                "timestamp": ...,
                "frame_id": ...,
                "width": 1920,
                "height": 1080,
                "channels": 3,
                "frame_data": ...,
                "integrity_hash": ...
            }

        The CameraSensor is responsible for acquisition,
        conversion, validation, metadata creation, and
        integrity generation.

        This function converts the external camera
        representation into an internal CameraFrame.
        """

        if not camera_data:

            raise ValueError(
                "No camera data received."
            )

        print(
            "[AI] Received camera data "
            "from OBC/cFS interface."
        )

        # ------------------------------------------------
        # Validate required fields
        # ------------------------------------------------

        required_fields = [
            "timestamp",
            "width",
            "height",
        ]

        for field in required_fields:

            if field not in camera_data:

                raise ValueError(
                    f"Camera data missing "
                    f"'{field}'."
                )

        # ------------------------------------------------
        # Extract metadata
        # ------------------------------------------------

        try:

            timestamp = float(
                camera_data["timestamp"]
            )

            width = int(
                camera_data["width"]
            )

            height = int(
                camera_data["height"]
            )

            channels = int(
                camera_data.get(
                    "channels",
                    3
                )
            )

        except (
            TypeError,
            ValueError
        ):

            raise ValueError(
                "Invalid camera metadata."
            )

        # ------------------------------------------------
        # Validate dimensions
        # ------------------------------------------------

        if width <= 0:

            raise ValueError(
                "Camera width must be positive."
            )

        if height <= 0:

            raise ValueError(
                "Camera height must be positive."
            )

        if channels <= 0:

            raise ValueError(
                "Camera channels must be positive."
            )

        # ------------------------------------------------
        # Frame data
        # ------------------------------------------------

        frame_data = camera_data.get(
            "frame_data"
        )

        # Frame data may be None in the current
        # metadata-only prototype.

        frame = CameraFrame(

            timestamp=timestamp,

            width=width,

            height=height,

            channels=channels,

            frame_data=frame_data,
        )

        print(
            "[AI] Camera telemetry converted "
            "to CameraFrame."
        )

        return self.process_camera(
            frame
        )

    # ========================================================
    # CAMERA PROCESSING
    # ========================================================

    def process_camera(
        self,
        frame: CameraFrame
    ):
        """
        Perform basic camera processing.

        Current implementation:

            - Frame dimension analysis
            - Pixel count
            - Estimated data values
            - Frame validation

        Future implementation:

            Camera frame
                ↓
            Decode
                ↓
            Preprocess
                ↓
            Neural network
                ↓
            Object detection
                ↓
            Terrain classification
                ↓
            Hazard detection
                ↓
            Navigation support
        """

        print(
            "[AI] Processing camera frame..."
        )

        # ------------------------------------------------
        # Pixel count
        # ------------------------------------------------

        pixel_count = (
            frame.width
            * frame.height
        )

        # ------------------------------------------------
        # Estimated channel values
        # ------------------------------------------------

        estimated_data_values = (
            pixel_count
            * frame.channels
        )

        camera_statistics = {

            "frame_width":
                frame.width,

            "frame_height":
                frame.height,

            "channels":
                frame.channels,

            "pixel_count":
                pixel_count,

            "estimated_data_values":
                estimated_data_values,

            "frame_status":
                "VALID",
        }

        return self.run_camera_analysis(
            frame,
            camera_statistics
        )

    # ========================================================
    # CAMERA ANALYSIS
    # ========================================================

    def run_camera_analysis(
        self,
        frame: CameraFrame,
        camera_statistics: dict
    ):
        """
        Perform higher-level camera analysis.

        Current version:
            No neural-network inference.

        Future:
            - Object detection
            - Terrain classification
            - Hazard detection
            - Semantic segmentation
            - LiDAR/camera sensor fusion
        """

        analysis_status = (
            "IMAGE_AVAILABLE"
        )

        result = {

            **camera_statistics,

            "analysis_status":
                analysis_status,

            "detected_object_count":
                0,

            "terrain_classification":
                "NOT_IMPLEMENTED",
        }

        return self.generate_camera_output(
            result
        )

    # ========================================================
    # CAMERA AI OUTPUT
    # ========================================================

    def generate_camera_output(
        self,
        result: dict
    ):
        """
        Generate compact camera-derived AI results.

        The complete image does not need to be included in
        normal CDH telemetry.

        The full-resolution image can remain in onboard
        storage and be downlinked when requested.
        """

        return {

            "processor":
                self.processor_name,

            "instrument":
                "CAMERA",

            "status":
                "SUCCESS",

            "analysis":
                result,
        }

    # ========================================================
    # AI CHECKSUM
    # ========================================================

    def generate_checksum(
        self,
        data: dict
    ):
        """
        Generate SHA-256 checksum.

        SHA-256 provides integrity checking.
        It does NOT encrypt the data.
        """

        encoded = json.dumps(
            data,
            sort_keys=True
        ).encode("utf-8")

        return hashlib.sha256(
            encoded
        ).hexdigest()

    # ========================================================
    # PACKAGE AI RESULT FOR F'
    # ========================================================

    def package_for_fprime(
        self,
        result: dict
    ):
        """
        Package an AI-derived result for F'.

        The AI result is kept compact so that the CDH
        telemetry path does not unnecessarily transmit
        full science datasets.
        """

        packet = {

            "source":
                "JETSON_ORIN_NX",

            "data":
                result,

            "checksum":
                self.generate_checksum(
                    result
                ),
        }

        return packet


# ============================================================
# SIMULATED LIDAR DATA
# ============================================================

def generate_dummy_lidar_data():
    """
    Generate simulated LiDAR points for standalone testing.
    """

    return [

        LidarPoint(
            x=0.50,
            y=0.20,
            z=0.10,
            intensity=0.90
        ),

        LidarPoint(
            x=1.20,
            y=0.10,
            z=0.05,
            intensity=0.80
        ),

        LidarPoint(
            x=2.00,
            y=0.30,
            z=0.20,
            intensity=0.70
        ),

        LidarPoint(
            x=0.40,
            y=-0.20,
            z=0.15,
            intensity=0.95
        ),

        LidarPoint(
            x=3.00,
            y=0.50,
            z=0.25,
            intensity=0.60
        ),
    ]


# ============================================================
# SIMULATED CAMERA DATA
# ============================================================

def generate_dummy_camera_data():
    """
    Generate simulated camera metadata for standalone testing.

    No actual image file is required for this prototype.
    """

    return {

        "timestamp":
            1787156837.0,

        "frame_id":
            1,

        "width":
            1920,

        "height":
            1080,

        "channels":
            3,

        "frame_data":
            None,

        "integrity_hash":
            "SIMULATED_CAMERA_HASH",
    }


# ============================================================
# STANDALONE TEST
# ============================================================

if __name__ == "__main__":

    print(
        "======================================"
    )

    print(
        "L'Base: Erebus AI Processor"
    )

    print(
        "NVIDIA Jetson Orin NX"
    )

    print(
        "======================================"
    )

    ai = AIProcessor()

    # ========================================================
    # LIDAR TEST
    # ========================================================

    print(
        "\n[TEST] LiDAR AI Processing"
    )

    lidar_data = (
        generate_dummy_lidar_data()
    )

    lidar_result = ai.process_lidar(
        lidar_data
    )

    print(
        json.dumps(
            lidar_result,
            indent=2
        )
    )

    lidar_packet = (
        ai.package_for_fprime(
            lidar_result
        )
    )

    print(
        "\n[TEST] LiDAR F' Packet"
    )

    print(
        json.dumps(
            lidar_packet,
            indent=2
        )
    )

    # ========================================================
    # CAMERA TEST
    # ========================================================

    print(
        "\n[TEST] Camera AI Processing"
    )

    camera_data = (
        generate_dummy_camera_data()
    )

    camera_result = (
        ai.receive_camera_data(
            camera_data
        )
    )

    print(
        json.dumps(
            camera_result,
            indent=2
        )
    )

    camera_packet = (
        ai.package_for_fprime(
            camera_result
        )
    )

    print(
        "\n[TEST] Camera F' Packet"
    )

    print(
        json.dumps(
            camera_packet,
            indent=2
        )
    )

    print(
        "\n======================================"
    )

    print(
        "AI PROCESSOR TEST COMPLETE"
    )

    print(
        "======================================"
    )