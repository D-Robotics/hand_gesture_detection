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
from launch_ros.parameter_descriptions import ParameterValue
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import GroupAction

def generate_launch_description():
    use_stereo = (os.getenv('CAM_TYPE') == 'stereo')
    stereonet_input_topic = '/stereonet_input'
    stereonet_depth_topic = '/StereoNetNode/stereonet_depth'
    stereo_distance_topic = '/tros_perc_fusion_distance'
    lowpass_input_topic = (stereo_distance_topic if use_stereo
                           else '/tros_perc_fusion')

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
    age_limit_arg = DeclareLaunchArgument(
        "age_limit", default_value="0",
        description="output age upper limit, 0 means no limit")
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
    stereo_image_width_arg = DeclareLaunchArgument(
        'stereo_image_width', default_value='1280',
        description='dual mipi stereo camera image width')
    stereo_image_height_arg = DeclareLaunchArgument(
        'stereo_image_height', default_value='720',
        description='dual mipi stereo camera image height')
    stereo_image_framerate_arg = DeclareLaunchArgument(
        'stereo_image_framerate', default_value='30.0',
        description='dual mipi stereo camera framerate')
    stereo_camera_calibration_file_path_arg = DeclareLaunchArgument(
        'stereo_camera_calibration_file_path', default_value='',
        description='dual mipi camera calibration file path')
    stereo_mipi_channel_arg = DeclareLaunchArgument(
        'stereo_mipi_channel', default_value='0',
        description='dual mipi camera left channel (top image)')
    stereo_mipi_channel2_arg = DeclareLaunchArgument(
        'stereo_mipi_channel2', default_value='2',
        description='dual mipi camera right channel (bottom image)')
    stereo_process_fps_arg = DeclareLaunchArgument(
        'stereo_process_fps', default_value='1.0',
        description='stereonet input throttling frequency in Hz')
    stereonet_model_file_path_arg = DeclareLaunchArgument(
        'stereonet_model_file_path',
        default_value=(
            os.path.join(
                get_package_share_directory('hobot_stereonet'),
                'config',
                'DStereoV2.4_int16_640_480.bin')
            if use_stereo else ''),
        description='hobot_stereonet model file path')
    lowpass_perc_sub_topic_arg = DeclareLaunchArgument(
        'lowpass_perc_sub_topic',
        default_value=lowpass_input_topic,
        description='lowpass filter input topic')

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
            'usb_video_device': LaunchConfiguration('usb_video_device'),
            'stereo_image_width': LaunchConfiguration('stereo_image_width'),
            'stereo_image_height': LaunchConfiguration('stereo_image_height'),
            'stereo_image_framerate': LaunchConfiguration(
                'stereo_image_framerate'),
            'stereo_camera_calibration_file_path': LaunchConfiguration(
                'stereo_camera_calibration_file_path'),
            'stereo_mipi_channel': LaunchConfiguration('stereo_mipi_channel'),
            'stereo_mipi_channel2': LaunchConfiguration(
                'stereo_mipi_channel2')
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
            {"age_limit": LaunchConfiguration("age_limit")},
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
            'gender_filter_window': LaunchConfiguration('gender_filter_window'),
            'lowpass_perc_sub_topic': LaunchConfiguration(
                'lowpass_perc_sub_topic')
        }.items()
    )

    stereo_actions = []
    if use_stereo:
        # 1Hz(可配置) 双目测距: 组合图节流后送 hobot_stereonet, 深度用于
        # stereo_distance_bridge 给检测框补充 distance 属性.
        stereonet_node = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('hobot_stereonet'),
                    'launch/stereonet_model.launch.py')),
            launch_arguments={
                'stereonet_model_file_path': LaunchConfiguration(
                    'stereonet_model_file_path'),
                'stereo_image_topic': stereonet_input_topic,
                'depth_image_topic': stereonet_depth_topic,
                'publish_pcd_enabled': 'False',
                'publish_visual_enabled': 'False',
                'publish_origin_enable': 'False',
                'publish_rectify_bgr': 'False',
                'log_level': 'warn'
            }.items()
        )
        stereo_distance_bridge_node = Node(
            package='stereo_distance_bridge',
            executable='stereo_distance_bridge',
            name='stereo_distance_bridge',
            output='screen',
            parameters=[
                {'stereo_image_topic': '/image_combine_raw'},
                {'stereonet_input_topic': stereonet_input_topic},
                {'depth_image_topic': stereonet_depth_topic},
                {'fusion_topic': LaunchConfiguration('pub_fusion_topic_name')},
                {'output_topic': stereo_distance_topic},
                {'stereo_process_fps': ParameterValue(
                    LaunchConfiguration('stereo_process_fps'),
                    value_type=float)}
            ],
            arguments=['--ros-args', '--log-level', 'warn']
        )
        stereo_actions = [stereonet_node, stereo_distance_bridge_node]

    group_action_face_lmk = GroupAction([
        face_landmarks_det_node,
        hand_static_gesture_det_node,
    ])

    group_action_batch = GroupAction([
        hand_lmk_det_node,
        hand_dynamic_gesture_det_node,
        face_gender_age_det_node,
        perc_fusion_node,
        *stereo_actions,
        tros_lowpass_filter_node
        ])

    ld = LaunchDescription()
    ld.add_action(max_slide_window_size_cmd)
    ld.add_action(gender_max_slide_window_size_cmd)
    ld.add_action(age_filter_window_arg)
    ld.add_action(gender_filter_window_arg)
    ld.add_action(age_limit_arg)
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
    ld.add_action(stereo_image_width_arg)
    ld.add_action(stereo_image_height_arg)
    ld.add_action(stereo_image_framerate_arg)
    ld.add_action(stereo_camera_calibration_file_path_arg)
    ld.add_action(stereo_mipi_channel_arg)
    ld.add_action(stereo_mipi_channel2_arg)
    ld.add_action(stereo_process_fps_arg)
    ld.add_action(stereonet_model_file_path_arg)
    ld.add_action(lowpass_perc_sub_topic_arg)
    ld.add_action(group_action_face_lmk)
    ld.add_action(group_action_batch)
    return ld
