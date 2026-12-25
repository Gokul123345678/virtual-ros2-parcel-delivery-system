from collections import deque

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.action import ActionClient

from p01_interfaces.action import DeliverParcel
from p01_interfaces.msg import RobotStatus
from p01_interfaces.srv import AddTask


class Dispatcher(Node):
    def __init__(self):
        super().__init__('dispatcher')
        self.queue = deque()
        self.busy = False
        self.robot_state = 'UNKNOWN'
        self.create_service(AddTask, 'add_task', self.add_task)
        self.create_subscription(RobotStatus, 'robot_status', self.on_status, 10)
        self.client = ActionClient(self, DeliverParcel, 'deliver_parcel')
        self.create_timer(1.0, self.try_next)
        self.get_logger().info('Dispatcher ready: call /add_task')

    def on_status(self, msg):
        if msg.state != self.robot_state:
            self.get_logger().info(
                f'{msg.robot_name}: {msg.state}, battery {msg.battery_percent:.0f}%')
        self.robot_state = msg.state

    def add_task(self, request, response):
        ok = bool(request.destination) and request.distance_m > 0.0
        if ok:
            self.queue.append((request.destination, request.distance_m))
        response.accepted = ok
        response.message = 'Added' if ok else 'Need a destination and distance > 0'
        response.queue_length = len(self.queue)
        return response

    def try_next(self):
        if self.busy or not self.queue or not self.client.server_is_ready():
            return
        self.busy = True
        goal = DeliverParcel.Goal()
        goal.destination, goal.distance_m = self.queue[0]
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_accepted)

    def on_accepted(self, future):
        handle = future.result()
        if not handle.accepted:
            self.busy = False        # keep it in the queue, try again later
            return
        self.queue.popleft()
        handle.get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, msg):
        self.get_logger().info(
            f'{msg.feedback.percent_complete:.0f}% done', throttle_duration_sec=1.0)

    def on_result(self, future):
        self.get_logger().info(future.result().result.message)
        self.busy = False


def main():
    rclpy.init()
    node = None
    try:
        node = Dispatcher()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
