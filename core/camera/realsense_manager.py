import pyrealsense2 as rs
import numpy as np
import cv2


class RealSenseManager:

    def __init__(
        self,
        width=1280,
        height=720,
        fps=30
    ):

        self.width = width
        self.height = height
        self.fps = fps

        self.pipeline = rs.pipeline()

        self.config = rs.config()

        self.config.enable_stream(
            rs.stream.color,
            self.width,
            self.height,
            rs.format.bgr8,
            self.fps
        )

        self.config.enable_stream(
            rs.stream.depth,
            self.width,
            self.height,
            rs.format.z16,
            self.fps
        )

        self.profile = None

    def start(self):

        self.profile = self.pipeline.start(
            self.config
        )

        print("[INFO] RealSense Started")

    def stop(self):

        self.pipeline.stop()

        print("[INFO] RealSense Stopped")

    def get_frames(self):

        frames = self.pipeline.wait_for_frames()

        color_frame = frames.get_color_frame()

        depth_frame = frames.get_depth_frame()

        if not color_frame or not depth_frame:
            return None, None

        color_image = np.asanyarray(
            color_frame.get_data()
        )

        return color_image, depth_frame

    def get_distance(
        self,
        depth_frame,
        x,
        y
    ):

        try:

            distance = depth_frame.get_distance(
                x,
                y
            )

            return round(distance, 2)

        except Exception:

            return 0.0