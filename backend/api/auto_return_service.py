"""
自动归还服务
处理设备的自动归还逻辑
"""
import logging
from django.utils import timezone
from django.db import transaction
from datetime import timedelta
from .models import Reservation, SystemConfig, UserActivity
from .device_utils import recalculate_device_status

logger = logging.getLogger(__name__)


class AutoReturnService:
    """自动归还服务"""
    
    @classmethod
    def is_auto_return_enabled(cls):
        """检查自动归还是否启用"""
        config = SystemConfig.get_config()
        return config.auto_return_enabled
    
    @classmethod
    def get_grace_period_minutes(cls):
        """获取宽限期（分钟）"""
        config = SystemConfig.get_config()
        return config.auto_return_grace_period
    
    @classmethod
    def get_expired_reservations(cls):
        """获取已过期且需要自动归还的预约"""
        if not cls.is_auto_return_enabled():
            return Reservation.objects.none()
        
        now = timezone.now()
        grace_period = timedelta(minutes=cls.get_grace_period_minutes())
        cutoff_time = now - grace_period
        
        # 查找已过期且超过宽限期的预约
        expired_reservations = Reservation.objects.filter(
            status='approved',
            end_time__lt=cutoff_time  # 结束时间 + 宽限期 < 现在
        ).select_related('device', 'user')
        
        return expired_reservations
    
    @classmethod
    def auto_return_device(cls, reservation):
        """自动归还单个设备"""
        try:
            with transaction.atomic():
                # 更新预约状态
                reservation.status = 'completed'
                reservation.actual_end_time = timezone.now()
                reservation.save()
                
                # 重新计算设备状态
                if reservation.device:
                    recalculate_device_status(reservation.device)
                
                # 记录活动日志
                UserActivity.objects.create(
                    user=reservation.user,
                    activity_type='auto_return',
                    description=f'Device "{reservation.device.name}" auto-returned after expiration',
                    related_reservation=reservation,
                    related_device=reservation.device,
                    details={
                        'auto_return': True,
                        'grace_period_minutes': cls.get_grace_period_minutes(),
                        'original_end_time': reservation.end_time.isoformat(),
                        'actual_return_time': reservation.actual_end_time.isoformat()
                    }
                )
                
                logger.info(
                    f"Auto-returned device: {reservation.device.name} "
                    f"(Reservation ID: {reservation.id}, User: {reservation.user.username})"
                )
                
                return True
                
        except Exception as e:
            logger.error(f"Failed to auto-return device for reservation {reservation.id}: {str(e)}")
            return False
    
    @classmethod
    def process_auto_returns(cls):
        """处理所有需要自动归还的设备"""
        if not cls.is_auto_return_enabled():
            logger.info("Auto-return is disabled, skipping processing")
            return {'processed': 0, 'success': 0, 'failed': 0}
        
        expired_reservations = cls.get_expired_reservations()
        
        results = {
            'processed': expired_reservations.count(),
            'success': 0,
            'failed': 0,
            'details': []
        }
        
        logger.info(f"Processing {results['processed']} expired reservations for auto-return")
        
        for reservation in expired_reservations:
            try:
                success = cls.auto_return_device(reservation)
                if success:
                    results['success'] += 1
                    results['details'].append({
                        'reservation_id': str(reservation.id),
                        'device_name': reservation.device.name,
                        'user': reservation.user.username,
                        'status': 'success'
                    })
                else:
                    results['failed'] += 1
                    results['details'].append({
                        'reservation_id': str(reservation.id),
                        'device_name': reservation.device.name,
                        'user': reservation.user.username,
                        'status': 'failed'
                    })
            except Exception as e:
                results['failed'] += 1
                results['details'].append({
                    'reservation_id': str(reservation.id),
                    'device_name': reservation.device.name if reservation.device else 'Unknown',
                    'user': reservation.user.username if reservation.user else 'Unknown',
                    'status': 'error',
                    'error': str(e)
                })
                logger.error(f"Error processing reservation {reservation.id}: {str(e)}")
        
        logger.info(
            f"Auto-return processing completed: "
            f"{results['success']} successful, {results['failed']} failed"
        )
        
        return results
    
    @classmethod
    def get_auto_return_status(cls):
        """获取自动归还状态信息"""
        config = SystemConfig.get_config()
        
        status = {
            'enabled': config.auto_return_enabled,
            'grace_period_minutes': config.auto_return_grace_period,
            'next_check_time': None,
            'pending_returns': 0
        }
        
        if config.auto_return_enabled:
            # 计算待归还的预约数量
            expired_reservations = cls.get_expired_reservations()
            status['pending_returns'] = expired_reservations.count()
            
            # 计算下次检查时间（假设每小时检查一次）
            now = timezone.now()
            next_hour = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            status['next_check_time'] = next_hour
        
        return status


class ManualReturnService:
    """手动归还服务"""
    
    @classmethod
    def manual_return_device(cls, reservation, operator_user):
        """手动归还设备"""
        try:
            with transaction.atomic():
                # 更新预约状态
                reservation.status = 'completed'
                reservation.actual_end_time = timezone.now()
                reservation.save()
                
                # 重新计算设备状态 - 确保设备变为available
                if reservation.device:
                    recalculate_device_status(reservation.device)
                    # 强制设置为available（如果没有其他活跃预约）
                    reservation.device.refresh_from_db()
                    if reservation.device.status != 'available':
                        # 检查是否有其他活跃预约
                        other_active = Reservation.objects.filter(
                            device=reservation.device,
                            status='approved',
                            start_time__lte=timezone.now(),
                            end_time__gte=timezone.now()
                        ).exclude(id=reservation.id).exists()
                        
                        if not other_active:
                            reservation.device.status = 'available'
                            reservation.device.save()
                
                # 记录活动日志
                UserActivity.objects.create(
                    user=operator_user,
                    activity_type='manual_return',
                    description=f'Manually returned device "{reservation.device.name}" for user {reservation.user.username}',
                    related_reservation=reservation,
                    related_device=reservation.device,
                    details={
                        'manual_return': True,
                        'operator': operator_user.username,
                        'original_end_time': reservation.end_time.isoformat(),
                        'actual_return_time': reservation.actual_end_time.isoformat(),
                        'early_return': reservation.actual_end_time < reservation.end_time
                    }
                )
                
                logger.info(
                    f"Manually returned device: {reservation.device.name} "
                    f"(Reservation ID: {reservation.id}, User: {reservation.user.username}, "
                    f"Operator: {operator_user.username})"
                )
                
                return True
                
        except Exception as e:
            logger.error(f"Failed to manually return device for reservation {reservation.id}: {str(e)}")
            return False