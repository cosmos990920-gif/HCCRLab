"""
创建与测试用户绑定的 Mock 数据
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import uuid

from api.models import (
    DeviceCategory, Location, Device, Reservation,
    Feedback, Notification, Accessory
)

User = get_user_model()


class Command(BaseCommand):
    help = '创建与测试用户（admin 和 labuser）绑定的 Mock 数据'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='清除现有数据后再创建',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('清除现有数据...')
            Notification.objects.all().delete()
            Feedback.objects.all().delete()
            Reservation.objects.all().delete()
            Accessory.objects.all().delete()
            Device.objects.all().delete()
            Location.objects.all().delete()
            DeviceCategory.objects.all().delete()
            User.objects.filter(is_superuser=False, is_staff=False).delete()
            self.stdout.write(self.style.SUCCESS('✓ 数据已清除'))

        self.stdout.write(self.style.SUCCESS('开始创建测试数据...'))
        
        # 1. 确保测试用户存在
        admin_user = self._ensure_test_users()
        
        # 2. 创建设备分类
        categories = self._create_categories()
        
        # 3. 创建位置
        locations = self._create_locations()
        
        # 4. 创建设备（由 admin 创建）
        devices = self._create_devices(admin_user, categories, locations)
        
        # 5. 创建配件
        accessories = self._create_accessories(devices, locations)
        
        # 6. 创建预约（labuser 预约设备）
        reservations = self._create_reservations(devices)
        
        # 7. 创建反馈
        feedbacks = self._create_feedbacks(devices)
        
        # 8. 创建通知
        self._create_notifications(reservations)
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('✓ 测试数据创建完成！'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write('')
        self.stdout.write('数据统计：')
        self.stdout.write(f'  - 用户: {User.objects.count()}')
        self.stdout.write(f'  - 设备分类: {DeviceCategory.objects.count()}')
        self.stdout.write(f'  - 位置: {Location.objects.count()}')
        self.stdout.write(f'  - 设备: {Device.objects.count()}')
        self.stdout.write(f'  - 配件: {Accessory.objects.count()}')
        self.stdout.write(f'  - 预约: {Reservation.objects.count()}')
        self.stdout.write(f'  - 反馈: {Feedback.objects.count()}')
        self.stdout.write(f'  - 通知: {Notification.objects.count()}')
        self.stdout.write('')
        self.stdout.write('测试账号：')
        self.stdout.write('  管理员: admin / admin123')
        self.stdout.write('  学生: labuser / labuser123')

    def _ensure_test_users(self):
        """确保测试用户存在"""
        self.stdout.write('检查测试用户...')
        
        # 创建或获取 admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@cardiff.ac.uk',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'department': 'IT Services',
                'phone_number': '+44 29 2087 4000',
                'bio': 'System administrator',
                'email_verified': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('  ✓ 创建管理员: admin'))
        else:
            self.stdout.write('  ✓ 管理员已存在: admin')

        # 创建或获取 labuser
        labuser, created = User.objects.get_or_create(
            username='labuser',
            defaults={
                'email': 'labuser@cardiff.ac.uk',
                'first_name': 'Lab',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
                'department': 'Computer Science',
                'student_id': 'C1234567',
                'phone_number': '+44 29 2087 5000',
                'year_of_study': 3,
                'bio': 'Computer Science student',
                'email_verified': True,
            }
        )
        if created:
            labuser.set_password('labuser123')
            labuser.save()
            self.stdout.write(self.style.SUCCESS('  ✓ 创建学生: labuser'))
        else:
            self.stdout.write('  ✓ 学生已存在: labuser')

        return admin_user

    def _create_categories(self):
        """创建设备分类"""
        self.stdout.write('创建设备分类...')
        
        categories_data = [
            {'name': '机器人', 'icon': 'robot', 'color': '#3B82F6', 'description': '各类机器人设备'},
            {'name': '传感器', 'icon': 'sensor', 'color': '#10B981', 'description': '各类传感器模块'},
            {'name': '微控制器', 'icon': 'microchip', 'color': '#F59E0B', 'description': '开发板和微控制器'},
            {'name': '工具', 'icon': 'tools', 'color': '#EF4444', 'description': '实验室工具设备'},
            {'name': '相机', 'icon': 'camera', 'color': '#8B5CF6', 'description': '摄像头和相机设备'},
            {'name': '电脑', 'icon': 'computer', 'color': '#6366F1', 'description': '笔记本电脑和台式机'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category, created = DeviceCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'  ✓ 创建分类: {cat_data["name"]}')
        
        return categories

    def _create_locations(self):
        """创建位置"""
        self.stdout.write('创建实验室位置...')
        
        locations_data = [
            {
                'name': '机器人实验室',
                'building': 'Engineering Building',
                'room': '101',
                'floor': '1F',
                'description': '主要用于机器人研究和开发',
                'contact_person': 'Dr. Smith',
                'contact_email': 'smith@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 6000',
            },
            {
                'name': '电子实验室',
                'building': 'Engineering Building',
                'room': '102',
                'floor': '1F',
                'description': '电子设备和传感器测试',
                'contact_person': 'Dr. Johnson',
                'contact_email': 'johnson@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 6001',
            },
            {
                'name': '计算机实验室',
                'building': 'Computer Science Building',
                'room': '201',
                'floor': '2F',
                'description': '计算机硬件和编程实验',
                'contact_person': 'Dr. Williams',
                'contact_email': 'williams@cardiff.ac.uk',
                'contact_phone': '+44 29 2087 6002',
            },
        ]
        
        locations = {}
        for loc_data in locations_data:
            location, created = Location.objects.get_or_create(
                name=loc_data['name'],
                defaults=loc_data
            )
            locations[loc_data['name']] = location
            if created:
                self.stdout.write(f'  ✓ 创建位置: {loc_data["name"]}')
        
        return locations

    def _create_devices(self, admin_user, categories, locations):
        """创建设备（由 admin 创建）"""
        self.stdout.write('创建设备（由 admin 创建）...')
        
        devices_data = [
            {
                'name': 'TurtleBot3 Burger',
                'category': categories['机器人'],
                'location': locations['机器人实验室'],
                'description': '小型教育机器人，适合学习 ROS 和机器人编程',
                'model_number': 'TB3-BURGER-001',
                'serial_number': 'TB3B20230001',
                'manufacturer': 'ROBOTIS',
                'status': 'available',
                'condition': 'excellent',
                'specifications': {
                    '尺寸': '138mm x 178mm x 192mm',
                    '重量': '1kg',
                    '最大速度': '0.22 m/s',
                    '传感器': 'LDS, IMU, Cliff',
                },
                'requires_training': True,
                'max_reservation_hours': 4,
                'advance_booking_days': 7,
            },
            {
                'name': 'Arduino Uno R3',
                'category': categories['微控制器'],
                'location': locations['电子实验室'],
                'description': '经典的 Arduino 开发板，适合初学者',
                'model_number': 'A000066',
                'serial_number': 'ARD20230001',
                'manufacturer': 'Arduino',
                'status': 'available',
                'condition': 'good',
                'specifications': {
                    '微控制器': 'ATmega328P',
                    '工作电压': '5V',
                    '数字 I/O': '14',
                    '模拟输入': '6',
                },
                'requires_training': False,
                'max_reservation_hours': 8,
                'advance_booking_days': 14,
            },
            {
                'name': 'HC-SR04 超声波传感器',
                'category': categories['传感器'],
                'location': locations['电子实验室'],
                'description': '超声波测距传感器，测量范围 2cm-400cm',
                'model_number': 'HC-SR04',
                'serial_number': 'HCSR20230001',
                'manufacturer': 'Generic',
                'status': 'available',
                'condition': 'good',
                'specifications': {
                    '工作电压': '5V',
                    '测量范围': '2cm - 400cm',
                    '精度': '3mm',
                    '测量角度': '15度',
                },
                'requires_training': False,
                'max_reservation_hours': 4,
                'advance_booking_days': 7,
            },
            {
                'name': 'Raspberry Pi 4B',
                'category': categories['微控制器'],
                'location': locations['计算机实验室'],
                'description': '强大的单板计算机，适合 IoT 和 AI 项目',
                'model_number': 'RPI4-4GB',
                'serial_number': 'RPI20230001',
                'manufacturer': 'Raspberry Pi Foundation',
                'status': 'available',
                'condition': 'excellent',
                'specifications': {
                    'CPU': 'Quad-core Cortex-A72 1.5GHz',
                    'RAM': '4GB LPDDR4',
                    'USB': '2x USB 3.0, 2x USB 2.0',
                    '网络': 'Gigabit Ethernet, WiFi, Bluetooth',
                },
                'requires_training': False,
                'max_reservation_hours': 8,
                'advance_booking_days': 14,
            },
            {
                'name': 'Logitech C920 网络摄像头',
                'category': categories['相机'],
                'location': locations['计算机实验室'],
                'description': '高清网络摄像头，适合视频会议和录制',
                'model_number': 'C920',
                'serial_number': 'LOG20230001',
                'manufacturer': 'Logitech',
                'status': 'maintenance',
                'condition': 'good',
                'specifications': {
                    '分辨率': '1080p @ 30fps',
                    '视野': '78度',
                    '对焦': '自动对焦',
                    '麦克风': '立体声',
                },
                'requires_training': False,
                'max_reservation_hours': 4,
                'advance_booking_days': 7,
            },
            {
                'name': 'Dell Latitude 3420 笔记本',
                'category': categories['电脑'],
                'location': locations['计算机实验室'],
                'description': '基础配置笔记本电脑，适合日常开发和学习',
                'model_number': 'LAT-3420-001',
                'serial_number': 'DELL20230001',
                'manufacturer': 'Dell',
                'status': 'available',
                'condition': 'good',
                'specifications': {
                    'CPU': 'Intel Core i5-1135G7',
                    'RAM': '8GB DDR4',
                    '存储': '256GB SSD',
                    '显示屏': '14" FHD (1920x1080)',
                    '操作系统': 'Windows 11 Pro',
                    '重量': '1.6kg',
                },
                'requires_training': False,
                'max_reservation_hours': 24,
                'advance_booking_days': 14,
            },
            {
                'name': 'Lenovo ThinkPad P15 工作站',
                'category': categories['电脑'],
                'location': locations['计算机实验室'],
                'description': '高性能移动工作站，适合机器学习和3D建模',
                'model_number': 'TP-P15-001',
                'serial_number': 'LEN20230001',
                'manufacturer': 'Lenovo',
                'status': 'available',
                'condition': 'excellent',
                'specifications': {
                    'CPU': 'Intel Core i7-11800H',
                    'RAM': '32GB DDR4',
                    '存储': '1TB NVMe SSD',
                    'GPU': 'NVIDIA RTX A2000 4GB',
                    '显示屏': '15.6" 4K (3840x2160)',
                    '操作系统': 'Ubuntu 22.04 LTS',
                    '重量': '2.7kg',
                },
                'requires_training': True,
                'max_reservation_hours': 48,
                'advance_booking_days': 21,
            },
            {
                'name': 'MacBook Pro 14" M2',
                'category': categories['电脑'],
                'location': locations['计算机实验室'],
                'description': 'Apple M2 芯片笔记本，适合 iOS 开发和视频编辑',
                'model_number': 'MBP14-M2-001',
                'serial_number': 'APPLE20230001',
                'manufacturer': 'Apple',
                'status': 'available',
                'condition': 'excellent',
                'specifications': {
                    'CPU': 'Apple M2 Pro (12核)',
                    'RAM': '16GB 统一内存',
                    '存储': '512GB SSD',
                    'GPU': '19核 GPU',
                    '显示屏': '14.2" Liquid Retina XDR',
                    '操作系统': 'macOS Sonoma',
                    '重量': '1.6kg',
                },
                'requires_training': False,
                'max_reservation_hours': 24,
                'advance_booking_days': 14,
            },
        ]
        
        devices = []
        for dev_data in devices_data:
            device, created = Device.objects.get_or_create(
                serial_number=dev_data['serial_number'],
                defaults={**dev_data, 'created_by': admin_user}
            )
            devices.append(device)
            if created:
                self.stdout.write(f'  ✓ 创建设备: {dev_data["name"]} ({dev_data["status"]})')
        
        return devices

    def _create_reservations(self, devices):
        """创建预约（labuser 预约设备）"""
        self.stdout.write('创建预约记录（labuser 的预约）...')
        
        labuser = User.objects.get(username='labuser')
        admin = User.objects.get(username='admin')
        now = timezone.now()
        
        reservations_data = [
            {
                'device': devices[0],  # TurtleBot3
                'user': labuser,
                'start_time': now + timedelta(days=1, hours=10),
                'end_time': now + timedelta(days=1, hours=14),
                'duration_hours': 4,
                'purpose': '学习 ROS 导航和 SLAM 算法',
                'notes': '需要使用机器人进行课程项目实验',
                'priority': 'normal',
                'status': 'approved',
                'approved_by': admin,
                'approved_at': now,
            },
            {
                'device': devices[1],  # Arduino
                'user': labuser,
                'start_time': now + timedelta(days=2, hours=14),
                'end_time': now + timedelta(days=2, hours=18),
                'duration_hours': 4,
                'purpose': '开发温度监控系统',
                'notes': '需要配合传感器使用',
                'priority': 'normal',
                'status': 'pending',
            },
            {
                'device': devices[3],  # Raspberry Pi
                'user': labuser,
                'start_time': now - timedelta(days=2),
                'end_time': now - timedelta(days=2) + timedelta(hours=6),
                'duration_hours': 6,
                'purpose': '完成 IoT 课程作业',
                'notes': '已完成实验',
                'priority': 'normal',
                'status': 'completed',
                'approved_by': admin,
                'approved_at': now - timedelta(days=3),
                'actual_start_time': now - timedelta(days=2),
                'actual_end_time': now - timedelta(days=2) + timedelta(hours=6),
            },
            {
                'device': devices[5],  # Dell 笔记本
                'user': labuser,
                'start_time': now + timedelta(days=3),
                'end_time': now + timedelta(days=5),
                'duration_hours': 48,
                'purpose': 'Web 开发课程项目',
                'notes': '需要用于前端开发和测试',
                'priority': 'normal',
                'status': 'pending',
            },
            {
                'device': devices[6],  # Lenovo 工作站
                'user': labuser,
                'start_time': now - timedelta(days=1),
                'end_time': now + timedelta(days=1),
                'duration_hours': 48,
                'purpose': '机器学习模型训练',
                'notes': '需要使用 GPU 进行深度学习训练',
                'priority': 'high',
                'status': 'approved',
                'approved_by': admin,
                'approved_at': now - timedelta(days=2),
                'actual_start_time': now - timedelta(days=1),
            },
        ]
        
        reservations = []
        for res_data in reservations_data:
            reservation = Reservation.objects.create(**res_data)
            reservations.append(reservation)
            status_text = {
                'pending': '待审批',
                'approved': '已批准',
                'completed': '已完成',
            }.get(res_data['status'], res_data['status'])
            self.stdout.write(f'  ✓ 创建预约: {res_data["device"].name} - {status_text}')
        
        return reservations

    def _create_feedbacks(self, devices):
        """创建反馈"""
        self.stdout.write('创建反馈记录...')
        
        labuser = User.objects.get(username='labuser')
        admin = User.objects.get(username='admin')
        now = timezone.now()
        
        feedbacks_data = [
            {
                'user': labuser,
                'device': devices[0],  # TurtleBot3
                'feedback_type': 'feature_request',
                'subject': '建议增加 TurtleBot 使用教程',
                'message': '希望能提供更详细的 ROS 导航配置教程，特别是 SLAM 部分。',
                'is_read': False,
            },
            {
                'user': labuser,
                'device': devices[3],  # Raspberry Pi
                'feedback_type': 'equipment_issue',
                'subject': 'Raspberry Pi WiFi 连接不稳定',
                'message': '使用过程中发现 WiFi 经常断开，需要重启才能恢复。',
                'is_read': True,
                'read_by': admin,
                'read_at': now - timedelta(days=1),
                'response': '已检查设备，更新了系统和驱动，问题已解决。',
                'responded_by': admin,
                'responded_at': now - timedelta(days=1),
            },
        ]
        
        feedbacks = []
        for fb_data in feedbacks_data:
            feedback = Feedback.objects.create(**fb_data)
            feedbacks.append(feedback)
            self.stdout.write(f'  ✓ 创建反馈: {fb_data["subject"]}')
        
        return feedbacks

    def _create_accessories(self, devices, locations):
        """创建配件"""
        self.stdout.write('创建设备配件...')
        
        accessories_data = [
            # TurtleBot3 配件
            {
                'name': 'TurtleBot3 充电器',
                'description': '12V 5A 充电器，适用于 TurtleBot3',
                'device': devices[0],
                'location': locations['机器人实验室'],
            },
            {
                'name': 'TurtleBot3 备用电池',
                'description': 'LiPo 11.1V 1800mAh 备用电池',
                'device': devices[0],
                'location': locations['机器人实验室'],
            },
            # Arduino 配件
            {
                'name': 'USB Type-B 数据线',
                'description': 'Arduino Uno 专用 USB 数据线',
                'device': devices[1],
                'location': locations['电子实验室'],
            },
            {
                'name': '面包板套件',
                'description': '830孔面包板 + 跳线套装',
                'device': devices[1],
                'location': locations['电子实验室'],
            },
            {
                'name': 'LED 套件',
                'description': '各色 LED + 电阻套装',
                'device': devices[1],
                'location': locations['电子实验室'],
            },
            # 超声波传感器配件
            {
                'name': '杜邦线套装',
                'description': '公对公、公对母、母对母杜邦线',
                'device': devices[2],
                'location': locations['电子实验室'],
            },
            # Raspberry Pi 配件
            {
                'name': 'Raspberry Pi 电源适配器',
                'description': '5V 3A USB-C 电源适配器',
                'device': devices[3],
                'location': locations['计算机实验室'],
            },
            {
                'name': 'microSD 卡 32GB',
                'description': 'Class 10 高速 microSD 卡，预装系统',
                'device': devices[3],
                'location': locations['计算机实验室'],
            },
            {
                'name': 'HDMI 线',
                'description': 'micro HDMI 转 HDMI 线缆',
                'device': devices[3],
                'location': locations['计算机实验室'],
            },
            {
                'name': 'Raspberry Pi 散热片套装',
                'description': 'CPU + RAM 散热片',
                'device': devices[3],
                'location': locations['计算机实验室'],
            },
            # 摄像头配件
            {
                'name': '三脚架',
                'description': '可调节高度三脚架，适用于网络摄像头',
                'device': devices[4],
                'location': locations['计算机实验室'],
            },
            # Dell 笔记本配件
            {
                'name': 'Dell 电源适配器 65W',
                'description': 'USB-C 电源适配器',
                'device': devices[5],
                'location': locations['计算机实验室'],
            },
            {
                'name': '无线鼠标',
                'description': 'Logitech M185 无线鼠标',
                'device': devices[5],
                'location': locations['计算机实验室'],
            },
            {
                'name': '笔记本包',
                'description': '14寸笔记本保护包',
                'device': devices[5],
                'location': locations['计算机实验室'],
            },
            # Lenovo 工作站配件
            {
                'name': 'Lenovo 电源适配器 170W',
                'description': '高功率电源适配器',
                'device': devices[6],
                'location': locations['计算机实验室'],
            },
            {
                'name': '外接显示器',
                'description': 'Dell 27" 4K 显示器',
                'device': devices[6],
                'location': locations['计算机实验室'],
            },
            {
                'name': '机械键盘',
                'description': 'Cherry MX 机械键盘',
                'device': devices[6],
                'location': locations['计算机实验室'],
            },
            # MacBook 配件
            {
                'name': 'MacBook 电源适配器 67W',
                'description': 'USB-C 电源适配器',
                'device': devices[7],
                'location': locations['计算机实验室'],
            },
            {
                'name': 'USB-C 扩展坞',
                'description': '多功能 USB-C Hub (HDMI, USB 3.0, SD卡)',
                'device': devices[7],
                'location': locations['计算机实验室'],
            },
            {
                'name': 'Magic Mouse',
                'description': 'Apple Magic Mouse 2',
                'device': devices[7],
                'location': locations['计算机实验室'],
            },
        ]
        
        accessories = []
        for acc_data in accessories_data:
            accessory = Accessory.objects.create(**acc_data)
            accessories.append(accessory)
            self.stdout.write(f'  ✓ 创建配件: {acc_data["name"]}')
        
        return accessories

    def _create_notifications(self, reservations):
        """创建通知"""
        self.stdout.write('创建通知...')
        
        labuser = User.objects.get(username='labuser')
        now = timezone.now()
        
        notifications_data = [
            {
                'user': labuser,
                'notification_type': 'reservation_approved',
                'priority': 'normal',
                'title': '预约已批准',
                'message': f'您的 {reservations[0].device.name} 预约已被批准。',
                'related_reservation': reservations[0],
                'is_read': False,
            },
            {
                'user': labuser,
                'notification_type': 'reservation_reminder',
                'priority': 'high',
                'title': '预约提醒',
                'message': f'您的 {reservations[0].device.name} 预约将在明天开始，请准时到达。',
                'related_reservation': reservations[0],
                'is_read': False,
            },
            {
                'user': labuser,
                'notification_type': 'system',
                'priority': 'normal',
                'title': '欢迎使用机器人仓库管理系统',
                'message': '感谢您使用我们的系统。如有任何问题，请随时联系管理员。',
                'is_read': True,
                'read_at': now - timedelta(days=5),
            },
        ]
        
        for notif_data in notifications_data:
            Notification.objects.create(**notif_data)
            self.stdout.write(f'  ✓ 创建通知: {notif_data["title"]}')
