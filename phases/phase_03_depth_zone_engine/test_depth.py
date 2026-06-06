import cv2
import pyrealsense2 as rs
import numpy as np


def main():

    pipeline = rs.pipeline()

    config = rs.config()

    config.enable_stream(
        rs.stream.color,
        1280,
        720,
        rs.format.bgr8,
        30
    )

    config.enable_stream(
        rs.stream.depth,
        1280,
        720,
        rs.format.z16,
        30
    )

    pipeline.start(config)

    print("[INFO] RealSense Started")

    try:

        while True:

            frames = pipeline.wait_for_frames()

            depth_frame = frames.get_depth_frame()

            color_frame = frames.get_color_frame()

            if not depth_frame or not color_frame:
                continue

            color_image = np.asanyarray(
                color_frame.get_data()
            )

            h, w, _ = color_image.shape

            center_x = w // 2
            center_y = h // 2

            distance = depth_frame.get_distance(
                center_x,
                center_y
            )

            print(
                f"Distance = {distance:.2f} m"
            )

            cv2.circle(
                color_image,
                (center_x, center_y),
                8,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                color_image,
                f"{distance:.2f}m",
                (center_x + 20, center_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "RealSense Depth Test",
                color_image
            )

            key = cv2.waitKey(1)

            if key == 27:
                break

    finally:

        pipeline.stop()

        cv2.destroyAllWindows()

        print(
            "[INFO] RealSense Stopped"
        )


if __name__ == "__main__":
    main()