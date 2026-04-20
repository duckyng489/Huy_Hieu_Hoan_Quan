import os
os.environ["RCUTILS_LOGGING_SEVERITY_THRESHOLD"] = "ERROR"

import math
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from tf2_ros import Buffer, TransformListener
from optimizer import optimize_route


def set_initial_pose(node, x=0.0, y=0.0, yaw=0.0):
    pub = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)

    msg = PoseWithCovarianceStamped()
    msg.header.frame_id = 'map'
    msg.header.stamp = node.get_clock().now().to_msg()

    msg.pose.pose.position.x = x
    msg.pose.pose.position.y = y

    msg.pose.pose.orientation.z = math.sin(yaw / 2.0)
    msg.pose.pose.orientation.w = math.cos(yaw / 2.0)

    # covariance mặc định
    msg.pose.covariance[0] = 0.25
    msg.pose.covariance[7] = 0.25
    msg.pose.covariance[35] = 0.068

    for _ in range(5):
        pub.publish(msg)
        rclpy.spin_once(node, timeout_sec=0.1)


def main():
    rclpy.init()

    nav = BasicNavigator()
    nav.waitUntilNav2Active()

    node = rclpy.create_node(
        'robot_patrol',
        parameter_overrides=[Parameter('use_sim_time', value=True)]
    )

    # 🔥 TỰ SET VỊ TRÍ BAN ĐẦU (KHÔNG CẦN CHẤM)
    set_initial_pose(node, x=0.0, y=0.0, yaw=0.0)

    buffer = Buffer()
    listener = TransformListener(buffer, node)

    curr_x = 0.0
    curr_y = 0.0

    for _ in range(50):
        rclpy.spin_once(node, timeout_sec=0.1)
        try:
            t = buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
            curr_x = t.transform.translation.x
            curr_y = t.transform.translation.y
            break
        except:
            continue

    all_rooms = [
        {"n": "r1", "x": 4.51, "y": 6.12},   {"n": "r2", "x": -4.43, "y": 6.33},
        {"n": "r3", "x": 7.71, "y": 3.45},   {"n": "r4", "x": -7.53, "y": 3.54},
        {"n": "r5", "x": 11.14, "y": 0.11},  {"n": "r6", "x": -10.61, "y": -0.89},
        {"n": "r7", "x": 10.76, "y": -5.08}, {"n": "r8", "x": -9.98, "y": -4.64},
        {"n": "r9", "x": 1.38, "y": -13.01}, {"n": "r10", "x": -1.16, "y": -13.08},
        {"n": "r11", "x": 8.28, "y": -17.81}, {"n": "r12", "x": -7.98, "y": -18.17},
        {"n": "r13", "x": 7.14, "y": -10.43}, {"n": "r14", "x": -7.24, "y": -10.21},
        {"n": "r15", "x": 1.78, "y": -22.22}, {"n": "r16", "x": -1.68, "y": -22.29},
        {"n": "r17", "x": 2.17, "y": -28.47}, {"n": "r18", "x": -2.40, "y": -27.78},
        {"n": "r19", "x": 8.33, "y": -31.87}, {"n": "r20", "x": -8.17, "y": -32.09},
        {"n": "r21", "x": 7.09, "y": -24.40}, {"n": "r22", "x": -7.32, "y": -24.40},
        {"n": "r23", "x": 1.43, "y": -38.35}, {"n": "r24", "x": -2.21, "y": -40.59},
        {"n": "r25", "x": -7.97, "y": -39.53}, {"n": "r26", "x": -8.58, "y": -35.85}
    ]

    ids = input("Nhap so phong: ")

    targets = [{"n": "START", "x": curr_x, "y": curr_y}]

    for i in ids.replace(",", " ").split():
        idx = int(i) - 1
        if 0 <= idx < len(all_rooms):
            targets.append(all_rooms[idx])

    dist_m = [[math.hypot(targets[j]["x"]-targets[i]["x"],
                          targets[j]["y"]-targets[i]["y"])
               for j in range(len(targets))] for i in range(len(targets))]

    path = optimize_route(dist_m)

    for i in path[1:]:
        p = targets[i]

        goal = PoseStamped()
        goal.header.frame_id = 'map'
        goal.header.stamp = nav.get_clock().now().to_msg()
        goal.pose.position.x = p["x"]
        goal.pose.position.y = p["y"]
        goal.pose.orientation.w = 1.0

        print(f"Di toi {p['n']}")

        nav.goToPose(goal)

        while not nav.isTaskComplete():
            pass

        if nav.getResult() != TaskResult.SUCCEEDED:
            print("Loi di chuyen")
            break

    rclpy.shutdown()


if __name__ == '__main__':
    main()