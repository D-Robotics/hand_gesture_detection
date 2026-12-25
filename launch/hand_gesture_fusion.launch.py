# Copyright (c) 2024，D-Robotics.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from launch import LaunchDescription
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import GroupAction

def generate_launch_description():
    log_level_arg = DeclareLaunchArgument(
        'log_level', default_value='warn')
    max_slide_window_size_cmd = DeclareLaunchArgument(
        "max_slide_window_size", default_value="30",
        description="max_slide_window_size")
    gender_max_slide_window_size_cmd = DeclareLaunchArgument(
        "gender_max_slide_window_size", default_value="31",
        description="gender_max_slide_window_size")
    age_filter_window_arg = DeclareLaunchArgument(
        "age_filter_window", default_value="15",
        description="sliding window size for age attribute smoothing")
    gender_filter_window_arg = DeclareLaunchArgument(
        "gender_filter_window", default_value="15",
        description="sliding window size for gender attribute smoothing")
    time_interval_sec_arg = DeclareLaunchArgument(
        'time_interval_sec',
        default_value='0.25',
        description='time interval for hand gesture voting')
    pub_fusion_topic_name_arg = DeclareLaunchArgument(
        'pub_fusion_topic_name',
        default_value='/tros_perc_fusion',
        description='tros fusion ai message publish topic')
    static_gesture_task_num_arg = DeclareLaunchArgument(
        'static_gesture_task_num',
        default_value='4',
        description='static gesture task num')
    dynamic_gesture_task_num_arg = DeclareLaunchArgument(
        'dynamic_gesture_task_num',
        default_value='4',
        description='dynamic gesture task num')

    # fb 回灌图源参数 (CAM_TYPE=fb 时生效), 透传给 mono2d_body_detection
    publish_image_source_arg = DeclareLaunchArgument(
        'publish_image_source', default_value='./config/test1.nv12',
        description='fb image source file')
    publish_image_format_arg = DeclareLaunchArgument(
        'publish_image_format', default_value='nv12',
        description='fb image format')
    publish_output_image_w_arg = DeclareLaunchArgument(
        'publish_output_image_w', default_value='0',
        description='fb output image width')
    publish_output_image_h_arg = DeclareLaunchArgument(
        'publish_output_image_h', default_value='0',
        description='fb output image height')
    usb_video_device_arg = DeclareLaunchArgument(
        'usb_video_device', default_value='/dev/video8',
        description='usb camera device')

    hand_lmk_det_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('hand_lmk_detection'),
                'launch/hand_lmk_detection.launch.py')),
        launch_arguments={
            'smart_topic': '/tros_perc_render',
            'hand_lmk_pub_topic': '/hobot_hand_lmk_detection',
            'publish_image_source': LaunchConfiguration(
                'publish_image_source'),
            'publish_image_format': LaunchConfiguration(
                'publish_image_format'),
            'publish_output_image_w': LaunchConfiguration(
                'publish_output_image_w'),
            'publish_output_image_h': LaunchConfiguration(
                'publish_output_image_h'),
            'usb_video_device': LaunchConfiguration('usb_video_device')
        }.items()
    )

    # 静态手势识别算法
    hand_static_gesture_det_node = Node(
        package='hand_gesture_detection',
        executable='hand_gesture_detection',
        name='hand_static_gesture_detection',
        output='screen',
        parameters=[
            {"ai_msg_pub_topic_name": "/hobot_hand_static_gesture_detection"},
            {"ai_msg_sub_topic_name": "/hobot_hand_lmk_detection"},
            {"is_dynamic_gesture": False},
            {"task_num": LaunchConfiguration('static_gesture_task_num')}
        ],
        arguments=['--ros-args', '--log-level', 'warn']
    )

    # 动态手势识别算法
    hand_dynamic_gesture_det_node = Node(
        package='hand_gesture_detection',
        executable='hand_gesture_detection',
        name='hand_dynamic_gesture_detection',
        output='screen',
        parameters=[
            {"ai_msg_pub_topic_name": "/hobot_hand_dynamic_gesture_detection"},
            {"ai_msg_sub_topic_name": "/hobot_hand_lmk_detection"},
            {"is_dynamic_gesture": True},
            {"time_interval_sec": LaunchConfiguration('time_interval_sec')},
            {"threshold": 0.5},
            {"task_num": LaunchConfiguration('dynamic_gesture_task_num')}
        ],
        arguments=['--ros-args', '--log-level', 'warn']
    )

    # 人脸106关键点检测 (output_mask: face target 附加凸包 mask 点集供 web 马赛克)
    face_landmarks_det_node = Node(
        package='face_landmarks_detection',
        executable='face_landmarks_detection',
        output='screen',
        parameters=[
            {"ai_msg_sub_topic_name": "/hobot_mono2d_body_detection"},
            {"ai_msg_pub_topic_name": "/hobot_face_landmarks_detection"},
            {"is_shared_mem_sub": 1},
            {"output_mask": True},
        ],
        arguments=['--ros-args', '--log-level',
                   LaunchConfiguration('log_level')]
    )

    # 人脸性别年龄检测, 订阅人脸关键点结果并附加 gender/age 属性
    face_gender_age_det_node = Node(
        package='face_gender_age_detection',
        executable='face_gender_age_detection',
        output='screen',
        parameters=[
            {"ai_msg_pub_topic_name": "/hobot_face_gender_age_detection"},
            {"ai_msg_sub_topic_name": "/hobot_face_landmarks_detection"},
            {"is_shared_mem_sub": 1},
            {"max_slide_window_size": LaunchConfiguration(
                "max_slide_window_size")},
            {"gender_max_slide_window_size": LaunchConfiguration(
                "gender_max_slide_window_size")},
        ],
        arguments=['--ros-args', '--log-level',
                   LaunchConfiguration('log_level')]
    )

    perc_fusion_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('tros_perception_fusion'),
                            'launch/perc_fusion.launch.py')),
        launch_arguments={
            'topic_name_base': '/hobot_hand_static_gesture_detection',
            'topic_names_fusion': '[/hobot_face_gender_age_detection, /hobot_face_landmarks_detection, /hobot_hand_dynamic_gesture_detection]',
            'pub_fusion_topic_name': LaunchConfiguration("pub_fusion_topic_name"),
            "log_level": LaunchConfiguration("log_level"),
        }.items(),
   )

    tros_lowpass_filter_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('tros_lowpass_filter'),
                         'launch/low_pass.launch.py')),
        launch_arguments={
            'age_filter_window': LaunchConfiguration('age_filter_window'),
            'gender_filter_window': LaunchConfiguration('gender_filter_window')
        }.items()
    )

    group_action_face_lmk = GroupAction([
        face_landmarks_det_node,
        hand_static_gesture_det_node,
    ])

    group_action_batch = GroupAction([
        hand_lmk_det_node,
        hand_dynamic_gesture_det_node,
        face_gender_age_det_node,
        perc_fusion_node,
        tros_lowpass_filter_node
        ])

    ld = LaunchDescription()
    ld.add_action(max_slide_window_size_cmd)
    ld.add_action(gender_max_slide_window_size_cmd)
    ld.add_action(age_filter_window_arg)
    ld.add_action(gender_filter_window_arg)
    ld.add_action(time_interval_sec_arg)
    ld.add_action(log_level_arg)
    ld.add_action(pub_fusion_topic_name_arg)
    ld.add_action(static_gesture_task_num_arg)
    ld.add_action(dynamic_gesture_task_num_arg)
    ld.add_action(publish_image_source_arg)
    ld.add_action(publish_image_format_arg)
    ld.add_action(publish_output_image_w_arg)
    ld.add_action(publish_output_image_h_arg)
    ld.add_action(usb_video_device_arg)
    ld.add_action(group_action_face_lmk)
    ld.add_action(group_action_batch)
    return ld
