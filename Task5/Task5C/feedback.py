#!/usr/bin/env python3

import math
import cv2
import cv2.aruco as aruco

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from geometry_msgs.msg import Pose2D

from cv_bridge import CvBridge
from rclpy.qos import qos_profile_sensor_data


class Feedback(Node):

    def __init__(self):

        super().__init__("feedback")

        ####################################################
        ## OpenCV Bridge
        ####################################################

        self.bridge = CvBridge()

        ####################################################
        ## Subscriber
        ####################################################

        self.create_subscription(
            Image,
            "/camera",
            self.image_callback,
            qos_profile_sensor_data
        )

        ####################################################
        ## Publisher
        ####################################################

        self.pose_pub = self.create_publisher(
            Pose2D,
            "/bot_pose",
            10
        )

        ####################################################
        ## ArUco Detector
        ####################################################

        self.dictionary = aruco.getPredefinedDictionary(
            aruco.DICT_4X4_100
        )

        self.parameters = aruco.DetectorParameters()

        self.detector = aruco.ArucoDetector(
            self.dictionary,
            self.parameters
        )

        ####################################################
        ## Robot Marker ID
        ####################################################

        self.robot_id = 1

        ####################################################
        ## Data Containers
        ####################################################

        # Robot Pose

        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_theta = 0.0

        # Corner Marker Centres

        self.corner_markers = {}

        ####################################################

        self.get_logger().info(
            "Feedback Node Started"
        )

    ########################################################

    def image_callback(self, msg):
        self.get_logger().info("Image received")
        ####################################################
        ## TODO 1
        ##
        ## Convert ROS Image to OpenCV Image.
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        ####################################################

        ####################################################
        ## TODO 2
        ##
        ## Detect all ArUco markers.
        corners, ids, rejected = self.detector.detectMarkers(frame)

        if ids is not None:
            self.get_logger().info(f"Detected IDs: {ids.flatten().tolist()}")
        ####################################################

        ####################################################
        ## TODO 3
        ##
        ## Draw detected markers.
        if ids is not None:
            aruco.drawDetectedMarkers(frame, corners, ids)
        ####################################################

        ####################################################
        ## TODO 4
        ##
        ## Loop through all detected markers.
        if ids is not None:

            for i, marker_id in enumerate(ids):
                marker_id=int(marker_id[0])
                pts = corners[i][0]
                self.get_logger().info(f"Detected marker ID: {marker_id}")
        ####################################################

        ####################################################
        ## TODO 5
        ##
        ## Compute the centre of every marker.
                cx = int(pts[:,0].mean())
                cy = int(pts[:,1].mean())
        ####################################################

        ####################################################
        ## TODO 6
        ##
        ## Compute the orientation (theta)
        ## of every detected marker.
                dx = pts[1][0] - pts[0][0]
                dy = pts[1][1] - pts[0][1]

                theta = math.atan2(dy, dx)
                cv2.circle(frame, (cx, cy), 5, (0,0,255), -1)
                self.get_logger().info(
                f"dx={dx:.1f}, dy={dy:.1f}"
                )
        ####################################################

        ####################################################
        ## TODO 7
        ##
        ## Store the centre coordinates of
        ## corner markers (IDs 0,1,2,3)
        ## inside self.corner_markers.
                if marker_id in [0,1,2,3]:
                    self.corner_markers[marker_id] = (cx, cy)
                    self.get_logger().info(
                        f"Corner {marker_id}: ({cx}, {cy})")
        ####################################################

        ####################################################
        ## TODO 8
        ##
        ## If the detected marker is the
        ## robot marker, update
        ##
        ## self.robot_x
        ## self.robot_y
        ## self.robot_theta
                if marker_id == self.robot_id:

                    self.robot_x = cx
                    self.robot_y = cy

                    pts = corners[i][0]

                    top_mid = (
                        (pts[0] + pts[1]) / 2
                    )

                    dx = top_mid[0] - cx
                    dy = top_mid[1] - cy

                    self.robot_theta = math.atan2(dy, dx)
                    self.get_logger().info(
                    f"Robot: x={self.robot_x:.1f}, y={self.robot_y:.1f}, theta={math.degrees(self.robot_theta):.1f}"
                    )
                    cv2.arrowedLine(
                        frame,
                        (cx, cy),
                        (int(top_mid[0]), int(top_mid[1])),
                        (255, 0, 0),
                        2,
                    )
                    self.get_logger().info(
                    f"Robot theta = {math.degrees(self.robot_theta):.1f}"
                    )
                    
        ####################################################

        ####################################################
        ## TODO 9
        ##
        ## Publish the robot pose on
        ## /bot_pose using Pose2D.
                pose = Pose2D()

                pose.x = float(self.robot_x)
                pose.y = float(self.robot_y)
                pose.theta = float(self.robot_theta)

                self.pose_pub.publish(pose)
        ####################################################

        ####################################################
        ## TODO 10
        ##
        ## Display the image with
        ## detected markers.
        cv2.imshow("Camera", frame)
        cv2.waitKey(1)
        ####################################################

############################################################


def main(args=None):

    rclpy.init(args=args)

    node = Feedback()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    cv2.destroyAllWindows()

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()