#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose

class MyNode(Node):

    def __init__(self):
        super().__init__("battery_node")
        self.battery = 100.0
        self.is_moving = False

        self.prev_x = None
        self.prev_y = None
        self.prev_theta = None

        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.battery_timer = self.create_timer(1.0, self.update_battery)
        self.telemetry_timer = self.create_timer(1.0, self.telemetry)
        self.get_logger().info('rover working')

    def pose_callback(self, msg):
        if self.prev_x is None:
            self.prev_x = msg.x
            self.prev_y = msg.y
            self.prev_theta = msg.theta
            return

        x = abs(msg.x - self.prev_x)
        y = abs(msg.y - self.prev_y)
        t = abs(msg.theta - self.prev_theta)

        movement = x + y + t

        if movement > 0.001:
            self.is_moving = True
        else:
            self.is_moving = False

        self.prev_x = msg.x
        self.prev_y = msg.y
        self.prev_theta = msg.theta

    def update_battery(self):
        if self.battery <= 0:
            self.battery = 0
            self.get_logger().error("battery dead")
            return

        if self.is_moving:
            self.battery -= 5
        else:
            self.battery -= 1

        if self.battery < 0:
            self.battery = 0
        if self.battery < 10:
            self.get_logger().warn(
                'low battery, battery = ' + str(round(self.battery, 1)) + '% '
            )

    def telemetry(self):
        status = "stopped"
        if (self.is_moving == True):
            status = "moving"
        self.get_logger().info(
            'Battery: ' + str(round(self.battery, 1)) + '% | Status: ' + status
        )


def main(args = None):
    rclpy.init(args=args)
    node = MyNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()