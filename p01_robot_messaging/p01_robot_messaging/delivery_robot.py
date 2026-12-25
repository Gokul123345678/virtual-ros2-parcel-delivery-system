
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor

from p01_interfaces.action import DeliverParcel
from p01_interfaces.msg import RobotStatus


class DeliveryRobot(Node):
    def __init__(self):
        super().__init__('delivery_robot')
        # Parameters are settings you can change without editing code.
        self.declare_parameter('robot_name', 'gokul_bot')
        self.declare_parameter('speed_mps', 1.0)
        self.declare_parameter('battery_drain_per_metre', 1.5)

        self.battery = 100.0
        self.state = 'IDLE'
        self.delivered = 0

        group = ReentrantCallbackGroup()   # lets the timer run during a delivery
        self.status_pub = self.create_publisher(RobotStatus, 'robot_status', 10)
        self.create_timer(1.0, self.publish_status, callback_group=group)
        self.server = ActionServer(
            self, DeliverParcel, 'deliver_parcel',
            execute_callback=self.deliver,
            goal_callback=self.check_goal,
            cancel_callback=lambda _: CancelResponse.ACCEPT,
            callback_group=group)
        self.get_logger().info('Delivery robot ready')

    def publish_status(self):
        if self.state != 'DELIVERING' and self.battery < 100.0:
            self.state = 'CHARGING'
            self.battery = min(100.0, self.battery + 2.0)
        elif self.state == 'CHARGING':
            self.state = 'IDLE'
        msg = RobotStatus()
        msg.robot_name = self.get_parameter('robot_name').value
        msg.battery_percent = float(self.battery)
        msg.state = self.state
        msg.parcels_delivered = self.delivered
        self.status_pub.publish(msg)

    def check_goal(self, goal):
        """Say no early if the job cannot be done."""
        needed = goal.distance_m * self.get_parameter('battery_drain_per_metre').value
        if self.state == 'DELIVERING' or goal.distance_m <= 0.0 or needed > self.battery:
            self.get_logger().warn(
                f'Rejected: needs {needed:.0f}% battery, have {self.battery:.0f}%')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def deliver(self, goal_handle):
        goal = goal_handle.request
        speed = max(0.05, self.get_parameter('speed_mps').value)
        drain = self.get_parameter('battery_drain_per_metre').value
        self.state = 'DELIVERING'
        done, step = 0.0, 0.2
        result = DeliverParcel.Result()
        while done < goal.distance_m:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.state = 'IDLE'
                result.message = 'Cancelled by user'
                return result
            time.sleep(step)
            moved = min(speed * step, goal.distance_m - done)
            done += moved
            self.battery = max(0.0, self.battery - moved * drain)
            fb = DeliverParcel.Feedback()
            fb.distance_remaining_m = float(goal.distance_m - done)
            fb.percent_complete = float(100.0 * done / goal.distance_m)
            goal_handle.publish_feedback(fb)
        self.delivered += 1
        self.state = 'IDLE'
        goal_handle.succeed()
        result.success = True
        result.message = f'Parcel delivered to {goal.destination}'
        return result


def main():
    rclpy.init()
    node = DeliveryRobot()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
