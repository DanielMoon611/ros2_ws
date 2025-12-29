#!/usr/bin/env python3

import sys
import threading

from PyQt5.QtWidgets import (
    QApplication, QWidget,
    QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QLineEdit,
    QTextEdit, QCheckBox, QGroupBox
)

import rclpy
from rclpy.node import Node
from my_ros2_assignment.srv import MoveArm


# ===============================
# ROS2 Service Client
# ===============================
class MoveArmClient(Node):

    def __init__(self):
        super().__init__('move_arm_gui_client')
        self.client = self.create_client(MoveArm, 'move_arm')

        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /move_arm service...')


# ===============================
# GUI
# ===============================
class MoveItGUI(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Robot Arm Controller (MoveIt2)")
        self.resize(1000, 600)

        # ROS node
        self.ros_node = MoveArmClient()
        self.ros_thread = threading.Thread(
            target=rclpy.spin,
            args=(self.ros_node,),
            daemon=True
        )
        self.ros_thread.start()

        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)

        # ---------- Control ----------
        control_box = QGroupBox("User Control")
        control_layout = QVBoxLayout()

        self.abs_check = QCheckBox("Absolute Coordinate")
        self.abs_check.setChecked(True)

        self.point_edit = QTextEdit()
        self.point_edit.setPlaceholderText(
            "Enter target points (one per line):\n"
            "x y z\n"
            "0.4 0.0 0.3"
        )

        self.vel_edit = QLineEdit("0.2")
        self.acc_edit = QLineEdit("0.2")

        run_btn = QPushButton("Execute")
        run_btn.clicked.connect(self.send_command)

        control_layout.addWidget(self.abs_check)
        control_layout.addWidget(QLabel("Target Points"))
        control_layout.addWidget(self.point_edit)
        control_layout.addWidget(QLabel("Velocity"))
        control_layout.addWidget(self.vel_edit)
        control_layout.addWidget(QLabel("Acceleration"))
        control_layout.addWidget(self.acc_edit)
        control_layout.addWidget(run_btn)

        control_box.setLayout(control_layout)

        # ---------- Status ----------
        status_box = QGroupBox("Robot Status")
        status_layout = QVBoxLayout()

        self.conn_label = QLabel("MoveIt: Connected")
        self.state_label = QLabel("State: Idle")

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)

        status_layout.addWidget(self.conn_label)
        status_layout.addWidget(self.state_label)
        status_layout.addWidget(QLabel("Log"))
        status_layout.addWidget(self.log_view)

        status_box.setLayout(status_layout)

        main_layout.addWidget(control_box, 2)
        main_layout.addWidget(status_box, 1)

    # ===============================
    # Service Call
    # ===============================
    def send_command(self):
        try:
            lines = self.point_edit.toPlainText().strip().splitlines()
            if not lines:
                self.log_view.append("No target points entered")
                return

            x_list, y_list, z_list = [], [], []

            for line in lines:
                x, y, z = map(float, line.split())
                x_list.append(x)
                y_list.append(y)
                z_list.append(z)

            req = MoveArm.Request()
            req.x = x_list
            req.y = y_list
            req.z = z_list
            req.is_relative = not self.abs_check.isChecked()
            req.velocity = float(self.vel_edit.text())
            req.acceleration = float(self.acc_edit.text())

            self.state_label.setText("State: Moving")
            self.log_view.append(
                f"Sending {len(x_list)} target points "
                f"({'ABS' if self.abs_check.isChecked() else 'REL'})"
            )

            future = self.ros_node.client.call_async(req)
            future.add_done_callback(self.handle_response)

        except Exception as e:
            self.log_view.append(f"Input error: {e}")
            self.state_label.setText("State: Idle")

    def handle_response(self, future):
        try:
            res = future.result()
            if res.success:
                self.log_view.append("Motion sequence completed successfully")
            else:
                self.log_view.append(f"Motion failed: {res.message}")
        except Exception as e:
            self.log_view.append(f"Service error: {e}")

        self.state_label.setText("State: Idle")


# ===============================
# Main
# ===============================
def main():
    rclpy.init()
    app = QApplication(sys.argv)
    gui = MoveItGUI()
    gui.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
