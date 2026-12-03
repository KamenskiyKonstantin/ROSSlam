#!/usr/bin/env python3
import math


import rospy
from sensor_msgs.msg import CameraInfo,Image as ROSImage
from std_msgs.msg import Header
import cv2
from cv_bridge import CvBridge
import numpy as np
from PIL import Image

SRC_IMAGE = Image.open('./src/static_assets/left.png')
class MockCameraStream:
    def __init__(self):
        self._rgb_pub = rospy.Publisher('zed/rgb/image_rect_color', ROSImage, queue_size=10)
        self._ci_pub = rospy.Publisher('zed/rgb/camera_info', CameraInfo, queue_size=10)
        self._depth_pub = rospy.Publisher('zed/depth/depth_registered', ROSImage, queue_size=10)

        rospy.Subscriber('zed2/zed_node/rgb/image_rect_color', ROSImage, self.rgb_callback)
        rospy.Subscriber('zed2/zed_node/rgb/camera_info', CameraInfo, self.ci_callback)
        rospy.Subscriber('zed2/zed_node/depth/depth_registered', ROSImage, self.depth_callback)
        self.ci = None
        self.depth = None
        self.rgb = None
        self.locked = False


    def submit(self):
        if not self.ci or not self.depth or not self.rgb:
            rospy.loginfo(f'Awaiting initialization, rejecting publish: CI: {self.ci}, DEPTH:{self.depth}, RGB: {self.rgb}')
            return
        self.locked = True
        header = Header(stamp=rospy.Time.now(), frame_id='camera')
        self.ci.header = header
        self.depth.header = header
        self.rgb.header = header

        self._rgb_pub.publish(self.rgb)
        self._ci_pub.publish(self.ci)
        self._depth_pub.publish(self.depth)

    def rgb_callback(self, msg):

        if not self.locked:
            self.rgb = msg

    def ci_callback(self, msg):
        if not self.locked:
            self.ci = msg

    def depth_callback(self, msg):
        if not self.locked:
            self.depth = msg
if __name__ == '__main__':
    rospy.init_node('fake_camera_node')
    rate = rospy.Rate(50)
    node = MockCameraStream()
    rospy.sleep(1)
    rospy.loginfo('Began publishing')
    while not rospy.is_shutdown():
        rate.sleep()
        node.submit()
