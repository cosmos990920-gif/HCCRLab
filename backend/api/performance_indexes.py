"""
数据库性能索引优化
为 MyBooking 和 Feedback 页面添加必要的索引
"""
from django.db import migrations, models


class Migration(migrations.Migration):
    """添加性能优化索引"""
    
    dependencies = [
        ('api', '0001_initial'),  # 根据实际情况调整
    ]

    operations = [
        # EnhancedReservation 索引优化
        migrations.AddIndex(
            model_name='enhancedreservation',
            index=models.Index(
                fields=['reservation', 'workflow_status', '-created_at'],
                name='enhanced_res_lookup_idx'
            ),
        ),
        migrations.AddIndex(
            model_name='enhancedreservation',
            index=models.Index(
                fields=['venue', 'workflow_status'],
                name='enhanced_res_venue_idx'
            ),
        ),
        
        # Reservation 索引优化
        migrations.AddIndex(
            model_name='reservation',
            index=models.Index(
                fields=['user', 'status', '-start_time'],
                name='reservation_user_status_idx'
            ),
        ),
        migrations.AddIndex(
            model_name='reservation',
            index=models.Index(
                fields=['device', 'start_time', 'end_time'],
                name='reservation_device_time_idx'
            ),
        ),
        
        # Feedback 索引优化
        migrations.AddIndex(
            model_name='feedback',
            index=models.Index(
                fields=['user', '-created_at'],
                name='feedback_user_created_idx'
            ),
        ),
        migrations.AddIndex(
            model_name='feedback',
            index=models.Index(
                fields=['feedback_type', 'is_read', '-created_at'],
                name='feedback_type_read_idx'
            ),
        ),
    ]
