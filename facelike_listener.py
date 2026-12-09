#!/usr/bin/env python3
"""A LISTENER BUILT LIKE THE RIG FACE'S FEED (v0.1.7 feed_main): same language (rclpy), same topics, same QoS (best effort; depth 1 for
clouds, 5 for the pose, 200 for the IMU), the same work in each callback, and a draw-like load (about 200 ms of work in each half second,
the figure the face logged on the Jetson on 12-08). It is NOT the face. Modes: all | nopose | poseonly | nodraw"""
import sys, time, threading, json, math
import numpy as np, rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import PointCloud2, Imu
from nav_msgs.msg import Odometry
mode = sys.argv[1] if len(sys.argv) > 1 else "all"; out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/facelike.json"
n = {"cloud": 0, "imu": 0, "reg": 0, "pose": 0}; box = {"reg": [], "pose": None}; lk = threading.Lock(); T0 = time.time()
def qos(d): return QoSProfile(depth=d, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
def on_cloud(m): n["cloud"] += 1
def on_imu(m):
    w = m.angular_velocity; g = math.degrees(math.sqrt(w.x * w.x + w.y * w.y + w.z * w.z)); n["imu"] += 1
def on_reg(m):
    with lk: box["reg"].append((m.data, m.point_step, m.width * m.height, time.time())); n["reg"] += 1
def on_pose(m):
    p = m.pose.pose.position; q = m.pose.pose.orientation; box["pose"] = ((p.x, p.y, p.z), (q.x, q.y, q.z, q.w), time.time()); n["pose"] += 1
def draw():
    room = np.zeros((0, 3), np.float32)
    while True:
        t = time.time()
        with lk: got, box["reg"] = box["reg"], []
        for data, step, cnt, _ in got:                                   # gather: the scan into the room, as the face does
            a = np.frombuffer(bytes(data), np.uint8).reshape(-1, step)[:, :12].copy().view(np.float32).reshape(-1, 3)
            room = np.concatenate([room, a[::4]])[-600000:]
        if mode != "nodraw":
            while time.time() - t < 0.20:                                # draw: about 200 ms of work, as logged on the Jetson
                if len(room): np.sort(room[:200000, 0])
                else: np.sort(np.random.rand(100000))
        json.dump({"t": round(time.time() - T0, 1), **n, "room": int(len(room))}, open(out, "w"))
        time.sleep(max(0.0, 0.5 - (time.time() - t)))
rclpy.init(); node = rclpy.create_node("facelike_feed")
if mode != "poseonly":
    node.create_subscription(PointCloud2, "/unilidar/cloud", on_cloud, qos(1)); node.create_subscription(Imu, "/unilidar/imu", on_imu, qos(200))
    node.create_subscription(PointCloud2, "/cloud_registered", on_reg, qos(1))
if mode != "nopose": node.create_subscription(Odometry, "/aft_mapped_to_init", on_pose, qos(5))
threading.Thread(target=draw, daemon=True).start()
rclpy.spin(node)
