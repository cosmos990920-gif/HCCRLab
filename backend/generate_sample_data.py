#!/usr/bin/env python
"""
生成示例数据脚本
Generate sample data for the Robot Warehouse system
"""
import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from django.utils import timezone
from api.models import (
    User, Device, Location, DeviceCategory, Venue, 
    Reservation, EnhancedReservation, Feedback, Notification
)

def create_categories():
    """创建设备分类"""
    print("📁 创建设备分类...")
    categories_data = [
        {'name': 'Robots', 'description': 'Various types of robots for research and education'},
        {'name': 'Sensors', 'description': 'Sensors and measurement devices'},
        {'name': 'Controllers', 'description': 'Control systems and microcontrollers'},
        {'name': 'Cameras', 'description': 'Cameras and imaging equipment'},
        {'name': 'Computers', 'description': 'Computing equipment and workstations'},
        {'name': 'Tools', 'description': 'Laboratory tools and equipment'},
    ]
    
    categories = []
    for cat_data in categories_data:
        category, created = DeviceCategory.objects.get_or_create(
            name=cat_data['name'],
            defaults={'description': cat_data['description']}
        )
        categories.append(category)
        if created:
            print(f"  ✅ 创建分类: {category.name}")
        else:
            print(f"  ℹ️  分类已存在: {category.name}")
    
    return categories

def create_locations():
    """创建位置"""
    print("\n📍 创建位置...")
    locations_data = [
        {'name': 'HCC Lab', 'building': 'Queen\'s Buildings', 'room': 'W/2.03', 'floor': 2},
        {'name': 'Robotics Lab', 'building': 'Queen\'s Buildings', 'room': 'W/2.05', 'floor': 2},
        {'name': 'Computer Lab', 'building': 'Queen\'s Buildings', 'room': 'W/1.12', 'floor': 1},
        {'name': 'Workshop', 'building': 'Queen\'s Buildings', 'room': 'W/0.15', 'floor': 0},
    ]
    
    locations = []
    for loc_data in locations_data:
        location, created = Location.objects.get_or_create(
            name=loc_data['name'],
            defaults=loc_data
        )
        locations.append(location)
        if created:
            print(f"  ✅ 创建位置: {location.name} - {location.building} {location.room}")
        else:
            print(f"  ℹ️  位置已存在: {location.name}")
    
    return locations

def create_venues(locations):
    """创建场地"""
    print("\n🏢 创建场地...")
    venues_data = [
        {'name': 'Venue 1', 'number': 1, 'location': locations[0], 'capacity': 10, 'description': 'Main working area in HCC Lab'},
        {'name': 'Venue 2', 'number': 2, 'location': locations[1], 'capacity': 8, 'description': 'Robot testing and development area'},
        {'name': 'Venue 3', 'number': 3, 'location': locations[2], 'capacity': 15, 'description': 'Computer workstation area'},
        {'name': 'Venue 4', 'number': 4, 'location': locations[3], 'capacity': 6, 'description': 'Equipment assembly and maintenance area'},
    ]
    
    venues = []
    for venue_data in venues_data:
        venue, created = Venue.objects.get_or_create(
            name=venue_data['name'],
            defaults=venue_data
        )
        venues.append(venue)
        if created:
            print(f"  ✅ 创建场地: {venue.name} (容量: {venue.capacity})")
        else:
            print(f"  ℹ️  场地已存在: {venue.name}")
    
    return venues

def create_devices(categories, locations):
    """创建设备"""
    print("\n🤖 创建设备...")
    
    devices_data = [
        # Robots
        {
            'name': 'TurtleBot3 Burger',
            'category': categories[0],
            'location': locations[1],
            'description': 'Compact and affordable mobile robot for education and research',
            'specifications': {'type': 'Mobile Robot', 'sensors': 'LiDAR, IMU', 'max_speed': '0.22 m/s'},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 48,
            'advance_booking_days': 14,
        },
        {
            'name': 'TurtleBot3 Waffle Pi',
            'category': categories[0],
            'location': locations[1],
            'description': 'Advanced mobile robot with enhanced computing power',
            'specifications': {'type': 'Mobile Robot', 'sensors': 'LiDAR, Camera, IMU', 'processor': 'Raspberry Pi 4'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 48,
            'advance_booking_days': 14,
        },
        {
            'name': 'UR5 Collaborative Robot',
            'category': categories[0],
            'location': locations[1],
            'description': 'Industrial collaborative robot arm',
            'specifications': {'type': 'Robot Arm', 'payload': '5kg', 'reach': '850mm', 'degrees_of_freedom': 6},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 24,
            'advance_booking_days': 7,
        },
        {
            'name': 'DJI Tello Drone',
            'category': categories[0],
            'location': locations[0],
            'description': 'Educational drone for programming and aerial robotics',
            'specifications': {'type': 'Drone', 'flight_time': '13 min', 'camera': '5MP', 'programmable': 'Yes'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 8,
            'advance_booking_days': 7,
        },
        
        # Sensors
        {
            'name': 'Intel RealSense D435',
            'category': categories[3],
            'location': locations[0],
            'description': 'Depth camera for 3D scanning and computer vision',
            'specifications': {'type': 'Depth Camera', 'resolution': '1920x1080', 'fps': '90', 'range': '10m'},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 24,
            'advance_booking_days': 14,
        },
        {
            'name': 'RPLiDAR A1',
            'category': categories[1],
            'location': locations[1],
            'description': '360° laser scanner for mapping and navigation',
            'specifications': {'type': 'LiDAR', 'range': '12m', 'scan_rate': '5.5Hz', 'resolution': '1°'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 24,
            'advance_booking_days': 14,
        },
        
        # Controllers
        {
            'name': 'Arduino Mega 2560',
            'category': categories[2],
            'location': locations[0],
            'description': 'Microcontroller board for robotics projects',
            'specifications': {'type': 'Microcontroller', 'pins': '54 digital', 'memory': '256KB'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 168,  # 1 week
            'advance_booking_days': 30,
        },
        {
            'name': 'Raspberry Pi 4 (4GB)',
            'category': categories[2],
            'location': locations[0],
            'description': 'Single-board computer for robotics and IoT',
            'specifications': {'type': 'SBC', 'ram': '4GB', 'cpu': 'Quad-core ARM', 'connectivity': 'WiFi, Bluetooth'},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 168,
            'advance_booking_days': 30,
        },
        
        # Computers
        {
            'name': 'Dell Precision Workstation',
            'category': categories[4],
            'location': locations[2],
            'description': 'High-performance workstation for simulation and development',
            'specifications': {'cpu': 'Intel Xeon', 'ram': '32GB', 'gpu': 'NVIDIA Quadro', 'storage': '1TB SSD'},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 8,
            'advance_booking_days': 7,
        },
        {
            'name': 'MacBook Pro 16"',
            'category': categories[4],
            'location': locations[2],
            'description': 'Portable workstation for development',
            'specifications': {'cpu': 'M1 Pro', 'ram': '16GB', 'storage': '512GB SSD', 'display': '16" Retina'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 24,
            'advance_booking_days': 7,
        },
        
        # Tools
        {
            'name': 'Oscilloscope Tektronix TBS2000',
            'category': categories[5],
            'location': locations[3],
            'description': 'Digital oscilloscope for electronics testing',
            'specifications': {'channels': '4', 'bandwidth': '200MHz', 'sample_rate': '2GS/s'},
            'status': 'available',
            'condition': 'excellent',
            'max_reservation_hours': 8,
            'advance_booking_days': 7,
        },
        {
            'name': '3D Printer Prusa i3 MK3S',
            'category': categories[5],
            'location': locations[3],
            'description': '3D printer for prototyping',
            'specifications': {'build_volume': '250x210x210mm', 'layer_height': '0.05-0.35mm', 'filament': 'PLA, PETG, ABS'},
            'status': 'available',
            'condition': 'good',
            'max_reservation_hours': 48,
            'advance_booking_days': 14,
        },
    ]
    
    devices = []
    for device_data in devices_data:
        device, created = Device.objects.get_or_create(
            name=device_data['name'],
            defaults=device_data
        )
        devices.append(device)
        if created:
            print(f"  ✅ 创建设备: {device.name} ({device.category.name})")
        else:
            print(f"  ℹ️  设备已存在: {device.name}")
    
    return devices

def create_sample_reservations(devices, venues):
    """创建示例预约"""
    print("\n📅 创建示例预约...")
    
    # Get users
    users = list(User.objects.filter(is_active=True))
    if not users:
        print("  ⚠️  没有可用用户，跳过预约创建")
        return []
    
    reservations = []
    now = timezone.now()
    
    # Create some past completed reservations
    for i in range(5):
        user = random.choice(users)
        device = random.choice(devices)
        
        start_time = now - timedelta(days=random.randint(7, 30), hours=random.randint(0, 23))
        end_time = start_time + timedelta(hours=random.randint(2, 8))
        
        reservation = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time,
            end_time=end_time,
            purpose=f"Research project - {device.category.name} testing",
            status='completed',
            approved_by=User.objects.filter(is_staff=True).first(),
            approved_at=start_time - timedelta(days=1),
            actual_start_time=start_time,
            actual_end_time=end_time,
        )
        reservations.append(reservation)
        print(f"  ✅ 创建已完成预约: {user.username} - {device.name}")
    
    # Create some upcoming approved reservations
    for i in range(3):
        user = random.choice(users)
        device = random.choice(devices)
        
        start_time = now + timedelta(days=random.randint(1, 7), hours=random.randint(9, 16))
        end_time = start_time + timedelta(hours=random.randint(2, 6))
        
        reservation = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time,
            end_time=end_time,
            purpose=f"Lab work - {device.name} usage",
            status='approved',
            approved_by=User.objects.filter(is_staff=True).first(),
            approved_at=now - timedelta(hours=random.randint(1, 24)),
        )
        
        # Create enhanced reservation with venue
        if venues:
            EnhancedReservation.objects.create(
                reservation=reservation,
                venue=random.choice(venues),
                workflow_status='approved',
            )
        
        reservations.append(reservation)
        print(f"  ✅ 创建已批准预约: {user.username} - {device.name}")
    
    # Create some pending reservations
    for i in range(2):
        user = random.choice(users)
        device = random.choice(devices)
        
        start_time = now + timedelta(days=random.randint(3, 10), hours=random.randint(9, 16))
        end_time = start_time + timedelta(hours=random.randint(2, 4))
        
        reservation = Reservation.objects.create(
            device=device,
            user=user,
            start_time=start_time,
            end_time=end_time,
            purpose=f"Project work - {device.category.name}",
            status='pending',
        )
        
        if venues:
            EnhancedReservation.objects.create(
                reservation=reservation,
                venue=random.choice(venues),
                workflow_status='pending_approval',
            )
        
        reservations.append(reservation)
        print(f"  ✅ 创建待审批预约: {user.username} - {device.name}")
    
    return reservations

def create_sample_feedback(devices):
    """创建示例反馈"""
    print("\n💬 创建示例反馈...")
    
    users = list(User.objects.filter(is_active=True))
    if not users or not devices:
        print("  ⚠️  没有可用用户或设备，跳过反馈创建")
        return []
    
    feedback_data = [
        {
            'message': 'The TurtleBot works great! Very easy to program and use for navigation experiments.',
            'feedback_type': 'compliment',
            'priority': 'low',
        },
        {
            'message': 'The camera on the drone seems to have some calibration issues. Could you check it?',
            'feedback_type': 'equipment_issue',
            'priority': 'normal',
        },
        {
            'message': 'Would be great to have more documentation on the UR5 robot arm programming.',
            'feedback_type': 'feature_request',
            'priority': 'low',
        },
    ]
    
    feedbacks = []
    for fb_data in feedback_data:
        user = random.choice(users)
        device = random.choice(devices)
        
        feedback = Feedback.objects.create(
            device=device,
            user=user,
            message=fb_data['message'],
            feedback_type=fb_data['feedback_type'],
            priority=fb_data['priority'],
            status='open',
        )
        feedbacks.append(feedback)
        print(f"  ✅ 创建反馈: {user.username} - {device.name}")
    
    return feedbacks

def main():
    """主函数"""
    print("🚀 开始生成示例数据...\n")
    
    try:
        # Create data
        categories = create_categories()
        locations = create_locations()
        venues = create_venues(locations)
        devices = create_devices(categories, locations)
        reservations = create_sample_reservations(devices, venues)
        feedbacks = create_sample_feedback(devices)
        
        # Summary
        print("\n" + "="*60)
        print("📊 数据生成完成！")
        print("="*60)
        print(f"✅ 分类: {DeviceCategory.objects.count()} 个")
        print(f"✅ 位置: {Location.objects.count()} 个")
        print(f"✅ 场地: {Venue.objects.count()} 个")
        print(f"✅ 设备: {Device.objects.count()} 个")
        print(f"✅ 预约: {Reservation.objects.count()} 个")
        print(f"✅ 反馈: {Feedback.objects.count()} 个")
        print("="*60)
        
        print("\n🎉 所有示例数据已成功创建！")
        print("\n你现在可以：")
        print("  1. 浏览设备列表")
        print("  2. 查看预约记录")
        print("  3. 测试预约功能")
        print("  4. 查看反馈信息")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return False
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
