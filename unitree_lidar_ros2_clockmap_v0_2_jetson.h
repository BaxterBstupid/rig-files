/**********************************************************************
 Copyright (c) 2020-2024, Unitree Robotics.Co.Ltd. All rights reserved.
***********************************************************************/

#pragma once

#define BOOST_BIND_NO_PLACEHOLDERS

#include <memory>
#include "iostream"
#include <string>
#include <stdio.h>
#include <iterator>
#include <algorithm>
#include <chrono>

#include <pcl/io/pcd_io.h>
#include <pcl/point_types.h>
#include <pcl_conversions/pcl_conversions.h>

#include "sensor_msgs/msg/point_cloud2.hpp"
#include "sensor_msgs/msg/imu.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/header.hpp"

#include "rclcpp/rclcpp.hpp"
#include "rclcpp/time.hpp"

#include "tf2_ros/transform_broadcaster.h"
#include "tf2/LinearMath/Quaternion.h"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"

// CLOCK MAP v0.2 (rig project, 2026-12-12): the L2's own time translated on to the Jetson's steady clock. v0.2: the same change laid on the JETSON's own driver file (md5 26d1c92e), which carries the L2 temperature publisher and the TF quaternion fix of 2026-08-28.
// Everything it adds is OFF unless the parameter hardware_clock_map is true; with it false this node is the maker's, line for line.
#include <time.h>
#include <cmath>
#include "lidar_clock_map.hpp"
static inline double rig_steady_now() { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }

// SDK
#include "unitree_lidar_sdk_pcl.h"


using std::placeholders::_1;

class UnitreeLidarSDKNode : public rclcpp::Node
{
public:
    explicit UnitreeLidarSDKNode(const rclcpp::NodeOptions &options = rclcpp::NodeOptions());

    ~UnitreeLidarSDKNode() {};

    void timer_callback();

protected:
    // ROS
    rclcpp::Publisher<sensor_msgs::msg::PointCloud2>::SharedPtr pub_cloud_;
    rclcpp::Publisher<sensor_msgs::msg::Imu>::SharedPtr pub_imu_;
    rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pub_temp_;
    rclcpp::TimerBase::SharedPtr timer_;
    std::shared_ptr<tf2_ros::TransformBroadcaster> broadcaster_;

    // Unitree Lidar Reader
    UnitreeLidarReader *lsdk_;

    // Config params
    int work_mode_;
    int initialize_type_;
    int local_port_;
    std::string local_ip_;
    int lidar_port_;
    std::string lidar_ip_;
    std::string serial_port_;
    int baudrate_;
    
    int cloud_scan_num_;
    bool use_system_timestamp_;
    double range_min_;
    double range_max_;

    std::string cloud_frame_;
    std::string cloud_topic_;

    std::string imu_frame_;
    std::string imu_topic_;

    // CLOCK MAP v0.2
    bool hardware_clock_map_ = false;
    LidarClockMap clock_map_;
    double offset0_ = 0.0;            // date clock minus steady clock, read ONCE when the node starts
    rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr pub_clock_;
    uint32_t last_imu_seq_ = 0;
    bool have_seq_ = false;
    double lost_imu_ = 0.0;           // IMU parcels whose running number never came
    double cloud_unmapped_ = 0.0;     // scans labelled by arrival because the line was not ready or did not fit them
    void publish_clock(double kind, double seq, double dev, double arrive, double mapped)
    {
        std_msgs::msg::Float64MultiArray m;
        m.data = {kind, seq, dev, arrive, mapped, clock_map_.rate(), clock_map_.scatter(), offset0_, lost_imu_, static_cast<double>(clock_map_.resets()), cloud_unmapped_};
        pub_clock_->publish(m);
    }
};

///////////////////////////////////////////////////////////////////

UnitreeLidarSDKNode::UnitreeLidarSDKNode(const rclcpp::NodeOptions &options)
    : Node("unitre_lidar_sdk_node", options)
{
    // load config parameters
    declare_parameter<int>("initialize_type", 2);
    declare_parameter<int>("work_mode", 0);
    declare_parameter<bool>("use_system_timestamp", true);
    declare_parameter<bool>("hardware_clock_map", false);
    declare_parameter<double>("range_min", 0);
    declare_parameter<double>("range_max", 50);
    declare_parameter<int>("cloud_scan_num", 18);

    declare_parameter<std::string>("serial_port", "/dev/ttyACM0");
    declare_parameter<int>("baudrate", 4000000);

    declare_parameter<int>("lidar_port", 6101);
    declare_parameter<std::string>("lidar_ip", "192.168.1.2");
    declare_parameter<int>("local_port", 6201);
    declare_parameter<std::string>("local_ip", "192.168.1.62");

    declare_parameter<std::string>("cloud_frame", "unilidar_lidar");
    declare_parameter<std::string>("cloud_topic", "unilidar/cloud");

    declare_parameter<std::string>("imu_frame", "unilidar_imu");
    declare_parameter<std::string>("imu_topic", "unilidar/imu");

    work_mode_ = get_parameter("work_mode").as_int();
    initialize_type_ = get_parameter("initialize_type").as_int();

    serial_port_ = get_parameter("serial_port").as_string();
    baudrate_ = get_parameter("baudrate").as_int();

    lidar_port_ = get_parameter("lidar_port").as_int();
    lidar_ip_ = get_parameter("lidar_ip").as_string();
    local_port_ = get_parameter("local_port").as_int();
    local_ip_ = get_parameter("local_ip").as_string();

    cloud_scan_num_ = get_parameter("cloud_scan_num").as_int();
    use_system_timestamp_ = get_parameter("use_system_timestamp").as_bool();
    hardware_clock_map_ = get_parameter("hardware_clock_map").as_bool();
    if (hardware_clock_map_)
    {
        use_system_timestamp_ = false;      // the library must hand over the L2's own time, untouched
        struct timespec a, b, c;
        clock_gettime(CLOCK_MONOTONIC, &a); clock_gettime(CLOCK_REALTIME, &b); clock_gettime(CLOCK_MONOTONIC, &c);
        offset0_ = (b.tv_sec + b.tv_nsec * 1e-9) - 0.5 * ((a.tv_sec + a.tv_nsec * 1e-9) + (c.tv_sec + c.tv_nsec * 1e-9));
        RCLCPP_INFO(this->get_logger(), "CLOCK MAP v0.2 ON: labels = the L2's own time translated to the steady clock, plus %.6f s (date minus steady, read once)", offset0_);
    }
    range_max_ = get_parameter("range_max").as_double();
    range_min_ = get_parameter("range_min").as_double();

    cloud_frame_ = get_parameter("cloud_frame").as_string();
    cloud_topic_ = get_parameter("cloud_topic").as_string();
    
    imu_frame_ = get_parameter("imu_frame").as_string();
    imu_topic_ = get_parameter("imu_topic").as_string();

    // Initialize UnitreeLidarReader
    lsdk_ = createUnitreeLidarReader();

    std::cout << "initialize_type_ = " << initialize_type_ << std::endl;

    if (initialize_type_ == 1)
    {
        lsdk_->initializeSerial(serial_port_, baudrate_,
                                cloud_scan_num_, use_system_timestamp_, range_min_, range_max_);
    }
    else if (initialize_type_ == 2)
    {
        lsdk_->initializeUDP(lidar_port_, lidar_ip_, local_port_, local_ip_,
                             cloud_scan_num_, use_system_timestamp_, range_min_, range_max_);
    }
    else
    {
        std::cout << "initialize_type is not right! exit now ...\n";
        exit(0);
    }

    lsdk_->setLidarWorkMode(work_mode_);

    // ROS2
    broadcaster_ = std::make_shared<tf2_ros::TransformBroadcaster>(*this);
    pub_cloud_ = this->create_publisher<sensor_msgs::msg::PointCloud2>(cloud_topic_, 10);
    pub_imu_ = this->create_publisher<sensor_msgs::msg::Imu>(imu_topic_, 10);
    if (hardware_clock_map_) pub_clock_ = this->create_publisher<std_msgs::msg::Float64MultiArray>("unilidar/clock", 100);
    pub_temp_ = this->create_publisher<std_msgs::msg::Float32>("/unilidar/apd_temperature", 10);
    timer_ = this->create_wall_timer(std::chrono::milliseconds(1), std::bind(&UnitreeLidarSDKNode::timer_callback, this));
}

void UnitreeLidarSDKNode::timer_callback()
{
    int result = lsdk_->runParse();
    const double arrive = hardware_clock_map_ ? rig_steady_now() : 0.0;   // CLOCK MAP: when this parcel reached us, on the steady clock
    static pcl::PointCloud<PointType>::Ptr cloudOut(new pcl::PointCloud<PointType>());

    // RCLCPP_INFO(this->get_logger(), "result = %d", result);

    if (result == LIDAR_IMU_DATA_PACKET_TYPE)
    {
        LidarImuData imu;
        lsdk_->getImuData(imu);

        if (lsdk_->getImuData(imu))
        {
            // publish imu message
            rclcpp::Time timestamp(imu.info.stamp.sec, imu.info.stamp.nsec);
            if (hardware_clock_map_)
            {
                const double dev = imu.info.stamp.sec + imu.info.stamp.nsec * 1e-9;
                if (have_seq_ && imu.info.seq > last_imu_seq_ + 1 && imu.info.seq - last_imu_seq_ < 100000) lost_imu_ += imu.info.seq - last_imu_seq_ - 1;
                last_imu_seq_ = imu.info.seq; have_seq_ = true;
                clock_map_.add(dev, arrive);
                const bool ok = clock_map_.ready();
                const double mapped = ok ? clock_map_.map(dev) : 0.0;
                timestamp = rclcpp::Time(static_cast<int64_t>(std::llround(((ok ? mapped : arrive) + offset0_) * 1e9)));
                publish_clock(1.0, imu.info.seq, dev, arrive, mapped);
                RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 10000, "CLOCK MAP: %s; steady seconds per L2 second %.6f; arrivals late by %.3f ms in the middle; IMU parcels lost %.0f; L2 clock resets %d; scans labelled by arrival %.0f",
                                     ok ? "ready" : "NOT READY (labels are arrival times)", clock_map_.rate(), clock_map_.scatter() * 1e3, lost_imu_, clock_map_.resets(), cloud_unmapped_);
            }

            sensor_msgs::msg::Imu imuMsg;
            imuMsg.header.frame_id = imu_frame_;
            imuMsg.header.stamp = timestamp;

            imuMsg.orientation.x = imu.quaternion[0];
            imuMsg.orientation.y = imu.quaternion[1];
            imuMsg.orientation.z = imu.quaternion[2];
            imuMsg.orientation.w = imu.quaternion[3];

            imuMsg.angular_velocity.x = imu.angular_velocity[0];
            imuMsg.angular_velocity.y = imu.angular_velocity[1];
            imuMsg.angular_velocity.z = imu.angular_velocity[2];

            imuMsg.linear_acceleration.x = imu.linear_acceleration[0];
            imuMsg.linear_acceleration.y = imu.linear_acceleration[1];
            imuMsg.linear_acceleration.z = imu.linear_acceleration[2];

            pub_imu_->publish(imuMsg);

            // publish tf from initial imu to real-time imu
            geometry_msgs::msg::TransformStamped transformStamped;
            transformStamped.header.stamp = this->now(); // 使用当前时间
            transformStamped.header.frame_id = imu_frame_ + "_initial"; // 父坐标系
            transformStamped.child_frame_id = imu_frame_; // 子坐标系
            transformStamped.transform.translation.x = 0;
            transformStamped.transform.translation.y = 0;
            transformStamped.transform.translation.z = 0;
            transformStamped.transform.rotation.x = imu.quaternion[0];
            transformStamped.transform.rotation.y = imu.quaternion[1];
            transformStamped.transform.rotation.z = imu.quaternion[2];
            transformStamped.transform.rotation.w = imu.quaternion[3];
            broadcaster_->sendTransform(transformStamped);

            // publish tf from imu to lidar
            transformStamped.header.frame_id = imu_frame_; // 父坐标系
            transformStamped.child_frame_id = cloud_frame_; // 子坐标系
            transformStamped.transform.translation.x = 0.007698;
            transformStamped.transform.translation.y = 0.014655;
            transformStamped.transform.translation.z = -0.00667;
            transformStamped.transform.rotation.x = 0;
            transformStamped.transform.rotation.y = 0;
            transformStamped.transform.rotation.z = 0;
            transformStamped.transform.rotation.w = 1;
            broadcaster_->sendTransform(transformStamped);
        }
    }
    else if (result == LIDAR_POINT_DATA_PACKET_TYPE)
    {
        // RCLCPP_INFO(this->get_logger(), "POINT_CLOUD");
        PointCloudUnitree cloud;
        if (lsdk_->getPointCloud(cloud))
        {
            transformUnitreeCloudToPCL(cloud, cloudOut);

            rclcpp::Time timestamp(
                static_cast<int32_t>(cloud.stamp),
                static_cast<uint32_t>((cloud.stamp - static_cast<int32_t>(cloud.stamp)) * 1e9));
            if (hardware_clock_map_)
            {
                // a scan's own time is its START; translated by the IMU's line. If the line is not ready, or puts the start after
                // the arrival or more than a second before it, the scan is labelled by arrival and counted.
                double mapped = clock_map_.ready() ? clock_map_.map(cloud.stamp) : 0.0;
                if (mapped != 0.0 && (mapped > arrive || arrive - mapped > 1.0)) mapped = 0.0;
                if (mapped == 0.0) cloud_unmapped_ += 1.0;
                timestamp = rclcpp::Time(static_cast<int64_t>(std::llround(((mapped != 0.0 ? mapped : arrive) + offset0_) * 1e9)));
                publish_clock(2.0, cloud.id, cloud.stamp, arrive, mapped);
            }

            sensor_msgs::msg::PointCloud2 cloud_msg;
            pcl::toROSMsg(*cloudOut, cloud_msg);
            cloud_msg.header.frame_id = cloud_frame_;
            cloud_msg.header.stamp = timestamp;

            pub_cloud_->publish(cloud_msg);
            std_msgs::msg::Float32 temp_msg;
            temp_msg.data = lsdk_->getLidarPointDataPacket().data.state.apd_temperature;
            pub_temp_->publish(temp_msg);
        }
    }
}