#!/usr/bin/env python3

import math

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Pose2D
from std_msgs.msg import Float64MultiArray

from bot_control.ik import inverse_kinematics


class GoToGoal(Node):

    def __init__(self):

        super().__init__("go_to_goal")

        ####################################################
        ## Subscriber
        ####################################################

        self.create_subscription(
            Pose2D,
            "/bot_pose",
            self.pose_callback,
            10
        )

        ####################################################
        ## Publisher
        ####################################################

        self.cmd_pub = self.create_publisher(
            Float64MultiArray,
            "/wheel_velocity_controller/commands",
            10
        )

        ####################################################
        ## Robot Pose
        ####################################################

        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_theta = 0.0

        ####################################################
        ## Goal Points
        ##
        ## Copy the corner marker coordinates
        ## obtained in Task 5C.
        ####################################################

        self.goal_points = [  
        (59, 62),# Top-left (Marker 8)
        (938, 61),# Top-right (Marker 10) 
        (939, 941),# Bottom-right (Marker 12) 
        (60, 942),# Bottom-left (Marker 4) 
        (59, 62),# Top-left (Marker 8)
        ]

        self.current_goal = 0

        ####################################################
        ## Controller Parameters
        ####################################################

        self.kp = 0.06

        self.goal_threshold = 30

        self.max_velocity = 5

        ####################################################

        self.get_logger().info(
            "Go To Goal Node Started."
        )

    ########################################################

    def pose_callback(self, msg):

        ####################################################
        ## TODO 1
        ##
        ## Update robot pose using
        ## Pose2D message.
        self.robot_x = msg.x
        self.robot_y = msg.y
        self.robot_theta = msg.theta
        ####################################################

        ####################################################
        ## TODO 2
        ##
        ## Check whether all goals
        ## have been reached.
        if self.current_goal >= len(self.goal_points):

            msg = Float64MultiArray()
            msg.data = [0.0, 0.0, 0.0]

            self.cmd_pub.publish(msg)
            return
        ####################################################

        ####################################################
        ## TODO 3
        ##
        ## Obtain the current goal
        ## coordinates.
        goal_x, goal_y = self.goal_points[self.current_goal]
        ####################################################

        ####################################################
        ## TODO 4
        ##
        ## Compute position error
        ##
        ## ex
        ## ey
        ex = goal_x - self.robot_x
        ey = goal_y - self.robot_y
        self.get_logger().info(
        f"Goal=({goal_x},{goal_y}) "
        f"Robot=({self.robot_x:.1f},{self.robot_y:.1f}) "
        f"theta={math.degrees(self.robot_theta):.1f}"
        )

        self.get_logger().info(
            f"ex={ex:.1f} ey={ey:.1f}"
        )
        ####################################################

        ####################################################
        ## TODO 5
        ##
        ## Compute Euclidean distance
        ## from the current goal.
        distance = math.sqrt(ex**2 + ey**2)
        ####################################################

        ####################################################
        ## TODO 6
        ##
        ## If distance is less than
        ## goal_threshold,
        ##
        ## move to next goal.
        self.get_logger().info(
            f"Goal {self.current_goal}: distance = {distance:.2f}"
        )
        if distance < self.goal_threshold:

           self.get_logger().info(
            f"Reached goal {self.current_goal}"
          )

           self.current_goal += 1

           self.get_logger().info(
            f"Moving to goal {self.current_goal}"
          )

           return
        ####################################################

        ####################################################
        ## TODO 7
        ##
        ## Compute desired robot
        ## velocity using a
        ## proportional controller.
        vx = self.kp*ex
        vy = self.kp*ey
        omega = 0
        
        ####################################################

        ####################################################
        ## TODO 8
        ##
        ## Convert world frame velocity
        ## into robot frame velocity.
        theta = self.robot_theta-math.pi/4

        vx_robot = (
            math.cos(theta) * vx +
            math.sin(theta) * vy
        )

        vy_robot = (
        -math.sin(theta) * vx +
        math.cos(theta) * vy
        )
        self.get_logger().info(
            f"vx_robot={vx_robot:.3f} vy_robot={vy_robot:.3f}"
        )
        self.get_logger().info(
        f"theta={math.degrees(self.robot_theta):.1f} "
        f"vx={vx:.3f} vy={vy:.3f} "
        f"vx_robot={vx_robot:.3f} vy_robot={vy_robot:.3f}"
        )
        ####################################################

        ####################################################
        ## TODO 9
        ##
        ## Limit the robot velocity.
        speed = math.sqrt(vx_robot**2 + vy_robot**2)

        if speed>self.max_velocity:

            scale = self.max_velocity / speed

            vx_robot *= scale
            vy_robot *= scale

        ####################################################

        ####################################################
        ## TODO 10
        ##
        ## Use inverse_kinematics()
        ## to compute wheel velocities.
        wl, wr, wb = inverse_kinematics(
            vx_robot,
            vy_robot,
            omega
        )
        ####################################################

        ####################################################
        ## TODO 11
        ##
        ## Publish wheel velocities
        ## to
        ##
        ## /wheel_velocity_controller/commands
        msg = Float64MultiArray()

        msg.data = [
            wl,
            wr,
            wb
        ]

        self.cmd_pub.publish(msg)
        ####################################################

        


############################################################


def main(args=None):

    rclpy.init(args=args)

    node = GoToGoal()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:

        pass

    node.destroy_node()

    rclpy.shutdown()


if __name__ == "__main__":
    main()