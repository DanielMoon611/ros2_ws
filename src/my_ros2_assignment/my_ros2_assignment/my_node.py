#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from geometry_msgs.msg import PoseStamped
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import (
    Constraints,
    PositionConstraint,
    OrientationConstraint
)
from shape_msgs.msg import SolidPrimitive
from my_ros2_assignment.srv import MoveArm


class MoveItServiceNode(Node):

    def __init__(self):
        super().__init__('moveit_service_node')

        self.client = ActionClient(self, MoveGroup, '/move_action')
        self.get_logger().info("Waiting for MoveGroup action...")
        self.client.wait_for_server()

        self.srv = self.create_service(
            MoveArm,
            'move_arm',
            self.move_arm_callback
        )

        self.get_logger().info("MoveArm service ready")

    # ----------------------------
    def move_arm_callback(self, request, response):
        for i in range(len(request.x)):
            ok = self.move_to_xyz(
                request.x[i],
                request.y[i],
                request.z[i],
                request.velocity,
                request.acceleration
            )
            if not ok:
                response.success = False
                response.message = "Motion failed"
                return response

        response.success = True
        response.message = "Motion completed"
        return response

    # ----------------------------
    def move_to_xyz(self, x, y, z, vel, acc):
        goal = MoveGroup.Goal()
        req = goal.request

        req.group_name = "manipulator"
        req.allowed_planning_time = 5.0
        req.max_velocity_scaling_factor = vel
        req.max_acceleration_scaling_factor = acc

        # --- Pose ---
        pose = PoseStamped()
        pose.header.frame_id = "base_link"
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z
        pose.pose.orientation.w = 1.0

        # --- Position constraint ---
        box = SolidPrimitive()
        box.type = SolidPrimitive.BOX
        box.dimensions = [0.002, 0.002, 0.002]

        pos_c = PositionConstraint()
        pos_c.header.frame_id = "base_link"
        pos_c.link_name = "link_6"   # ✅ tool0 ❌, link_6 ⭕
        pos_c.constraint_region.primitives.append(box)
        pos_c.constraint_region.primitive_poses.append(pose.pose)
        pos_c.weight = 1.0

        # --- Orientation constraint ---
        ori_c = OrientationConstraint()
        ori_c.header.frame_id = "base_link"
        ori_c.link_name = "link_6"
        ori_c.orientation = pose.pose.orientation
        ori_c.absolute_x_axis_tolerance = 3.14
        ori_c.absolute_y_axis_tolerance = 3.14
        ori_c.absolute_z_axis_tolerance = 3.14
        ori_c.weight = 1.0

        constraints = Constraints()
        constraints.position_constraints.append(pos_c)
        constraints.orientation_constraints.append(ori_c)

        req.goal_constraints.append(constraints)

        send = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send)

        result = send.result().get_result_async()
        rclpy.spin_until_future_complete(self, result)

        return True


def main():
    rclpy.init()
    node = MoveItServiceNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()
