#!/usr/bin/env python
"""
更新设备预订时间限制的脚本
解决预订时间不能超过24小时的问题
"""

import os
import django
import sys

# 设置Django环境
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'robot_warehouse.settings')
django.setup()

from api.models import Device, DeviceCategory

def update_reservation_limits():
    """更新设备的预订时间限制"""
    
    print("📋 正在检查当前设备的预订时间限制...")
    
    devices = Device.objects.filter(is_active=True)
    total_devices = devices.count()
    
    if total_devices == 0:
        print("⚠️  数据库中没有找到活跃的设备")
        return
    
    print(f"找到 {total_devices} 个活跃设备")
    
    # 显示当前设置
    print("\n当前设备预订限制：")
    for device in devices:
        print(f"- {device.name}: {device.max_reservation_hours}小时 (最多提前{device.advance_booking_days}天预订)")
    
    # 建议的新设置
    category_limits = {
        'robot': 72,        # 机器人设备：3天
        'computer': 168,    # 计算机设备：7天  
        'sensor': 48,       # 传感器设备：2天
        'tool': 24,         # 工具设备：1天
        'camera': 72,       # 摄像设备：3天
    }
    
    print("\n📝 建议的预订时间限制（基于设备类型）：")
    for category, hours in category_limits.items():
        days = hours // 24
        print(f"- {category}: {hours}小时 ({days}天)")
    
    # 更新设备限制
    updated_count = 0
    for device in devices:
        category_name = device.category.name.lower()
        
        # 匹配设备类型并设置相应的预订时间
        new_limit = None
        for key, hours in category_limits.items():
            if key in category_name:
                new_limit = hours
                break
        
        # 如果没有匹配的类型，使用通用设置
        if not new_limit:
            new_limit = 72  # 默认3天
        
        # 只更新那些当前限制为24小时的设备
        if device.max_reservation_hours == 24:
            device.max_reservation_hours = new_limit
            device.save(update_fields=['max_reservation_hours'])
            updated_count += 1
            print(f"✅ 已更新 {device.name}: {24}h → {new_limit}h")
    
    if updated_count > 0:
        print(f"\n🎉 成功更新了 {updated_count} 个设备的预订时间限制")
    else:
        print("\n💡 所有设备的预订限制都已经大于24小时，无需更新")
    
    print("\n📊 更新后的设备预订限制：")
    for device in Device.objects.filter(is_active=True):
        days = device.max_reservation_hours // 24
        hours_remaining = device.max_reservation_hours % 24
        time_str = f"{days}天" if hours_remaining == 0 else f"{days}天{hours_remaining}小时"
        print(f"- {device.name}: {device.max_reservation_hours}小时 ({time_str})")

if __name__ == '__main__':
    try:
        update_reservation_limits()
        print("\n✅ 预订时间限制更新完成！")
    except Exception as e:
        print(f"\n❌ 更新过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
