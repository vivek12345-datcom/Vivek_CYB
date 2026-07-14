#!/usr/bin/env python3

import math

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from std_msgs.msg import Float64MultiArray

from bot_control.ik import inverse_kinematics


class TraceSpiral(Node):

    def __init__(self):

        super().__init__("trace_spiral")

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

        # Define your Spiral Parameters
        self.t=0.0
        self.a=0.0
        self.b=0.05

        self.kp=2.0
        self.k_theta=1.5

    def odom_callback(self, msg):

        # ==========================================
        # TODO:
        #
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)

        self.theta = math.atan2(siny_cosp, cosy_cosp)
        

    def control_loop(self):

        # ==========================================
        # TODO:
        #
        self.t += 0.005

        # Desired spiral point
        r = self.a + self.b * self.t

        xd = r * math.cos(self.t)
        yd = r * math.sin(self.t)

        # Position error
        ex = xd - self.x
        ey = yd - self.y

        # Convert error to robot frame
        vx = self.kp * ( math.cos(self.theta)*ex + math.sin(self.theta)*ey )
        vy = self.kp * (-math.sin(self.theta)*ex + math.cos(self.theta)*ey )

        # Face tangent of spiral
        desired_heading = math.atan2(yd, xd)
        omega = self.k_theta * (desired_heading - self.theta)

        wl, wr, wb = inverse_kinematics(vx, vy, 0.0)

        msg = Float64MultiArray()
        msg.data = [wl, wr, wb]

        self.publisher.publish(msg)

def main(args=None):

    rclpy.init(args=args)

    node = TraceSpiral()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()