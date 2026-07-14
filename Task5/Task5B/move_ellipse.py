#!/usr/bin/env python3

import math

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from std_msgs.msg import Float64MultiArray

from bot_control.ik import inverse_kinematics


class TraceEllipse(Node):

    def __init__(self):

        super().__init__("trace_ellipse")

        self.publisher = self.create_publisher(
            Float64MultiArray,
            "/wheel_velocity_controller/commands",
            10
        )

        self.create_subscription(
            Odometry,
            "/odom",
            self.odom_callback,
            10
        )

        self.timer = self.create_timer(
            0.02,
            self.control_loop
        )

        # Current Robot Pose
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        # Ellipse Parameters
        self.a=1.0
        self.b=0.5

        self.t=0.0

        self.kp=2.0
        self.k_theta=1.2

        # Define your ellipse parameters

    def odom_callback(self, msg):

        # ==========================================
        # TODO:
        #
        # Update:
        self.x=msg.pose.pose.position.x
        self.y=msg.pose.pose.position.y

        q=msg.pose.pose.orientation
        siny_cosp = 2 * (q.w*q.z + q.x*q.y)
        cosy_cosp = 1 - 2 * (q.y*q.y + q.z*q.z)
        self.theta=math.atan2(siny_cosp,cosy_cosp)
        #
        # from the received odometry message.
        #
        # ==========================================

    def control_loop(self):

        # ==========================================
        # TODO:
        #
        # Increment the trajectory parameter.
        self.t+=0.005
        # Generate the desired point on the ellipse.
        xd = self.a * math.cos(self.t)
        yd = self.b * math.sin(self.t)
        # Calculate the position error.
        ex = xd - self.x
        ey = yd - self.y
        # Compute the required robot velocity
        # (vx, vy, omega) using the position error.
        vx = self.kp * (
        math.cos(self.theta) * ex +
        math.sin(self.theta) * ey
        )

        vy = self.kp * (
         -math.sin(self.theta) * ex +
         math.cos(self.theta) * ey
        )
        # Use inverse_kinematics() to obtain
        # wheel angular velocities
        omega = 0.0
        wl, wr, wb = inverse_kinematics(vx, vy, omega)
        # Publish the wheel angular velocities
        # using Float64MultiArray.
        msg = Float64MultiArray()

        msg.data = [wl, wr, wb]

        self.publisher.publish(msg)
        # ==========================================



def main(args=None):

    rclpy.init(args=args)

    node = TraceEllipse()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()