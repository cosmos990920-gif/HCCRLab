"""
邮件队列管理
用于处理 Gmail 速率限制问题
"""
import time
import threading
import queue
import logging
from django.core.mail import send_mail
from django.conf import settings
from smtplib import SMTPException

logger = logging.getLogger(__name__)


class EmailQueue:
    """简单的邮件队列实现，避免速率限制"""
    
    def __init__(self, delay_between_emails=2):
        self.queue = queue.Queue()
        self.delay_between_emails = delay_between_emails
        self.is_running = False
        self.worker_thread = None
        self._lock = threading.Lock()
    
    def start(self):
        """启动邮件发送工作线程"""
        with self._lock:
            if not self.is_running:
                self.is_running = True
                self.worker_thread = threading.Thread(target=self._worker, daemon=True)
                self.worker_thread.start()
                logger.info("Email queue worker started")
    
    def stop(self):
        """停止邮件发送工作线程"""
        with self._lock:
            self.is_running = False
            if self.worker_thread:
                self.worker_thread.join(timeout=5)
                logger.info("Email queue worker stopped")
    
    def enqueue(self, subject, message, recipient_email, html_message=None, priority=5):
        """
        将邮件加入队列
        
        Args:
            subject: 邮件主题
            message: 纯文本内容
            recipient_email: 收件人邮箱
            html_message: HTML 内容（可选）
            priority: 优先级（1-10，数字越小优先级越高）
        """
        email_data = {
            'subject': subject,
            'message': message,
            'recipient_email': recipient_email,
            'html_message': html_message,
            'priority': priority,
            'enqueued_at': time.time()
        }
        
        self.queue.put((priority, email_data))
        logger.info(f"Email enqueued for {recipient_email}: {subject}")
        
        # 确保工作线程正在运行
        self.start()
    
    def _worker(self):
        """工作线程，从队列中取出邮件并发送"""
        logger.info("Email queue worker thread started")
        
        while self.is_running:
            try:
                # 从队列获取邮件（超时 1 秒）
                try:
                    priority, email_data = self.queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # 发送邮件
                self._send_email(email_data)
                
                # 标记任务完成
                self.queue.task_done()
                
                # 延迟以避免速率限制
                if not self.queue.empty():
                    time.sleep(self.delay_between_emails)
                
            except Exception as e:
                logger.error(f"Error in email queue worker: {str(e)}")
        
        logger.info("Email queue worker thread stopped")
    
    def _send_email(self, email_data):
        """发送单封邮件，带重试机制"""
        max_retries = 3
        retry_delay = 5  # 秒
        
        for attempt in range(max_retries):
            try:
                send_mail(
                    subject=email_data['subject'],
                    message=email_data['message'],
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email_data['recipient_email']],
                    html_message=email_data['html_message'],
                    fail_silently=False
                )
                
                wait_time = time.time() - email_data['enqueued_at']
                logger.info(
                    f"Email sent to {email_data['recipient_email']}: {email_data['subject']} "
                    f"(waited {wait_time:.1f}s in queue)"
                )
                return True
                
            except SMTPException as e:
                error_str = str(e).lower()
                
                if attempt < max_retries - 1:
                    if 'connection refused' in error_str or '111' in error_str:
                        logger.warning(
                            f"SMTP connection refused (attempt {attempt + 1}/{max_retries}), "
                            f"retrying in {retry_delay}s"
                        )
                        time.sleep(retry_delay)
                        retry_delay *= 2  # 指数退避
                        continue
                    elif 'rate limit' in error_str or '421' in error_str:
                        logger.warning(
                            f"Rate limit hit (attempt {attempt + 1}/{max_retries}), "
                            f"retrying in {retry_delay * 2}s"
                        )
                        time.sleep(retry_delay * 2)
                        continue
                
                logger.error(f"Failed to send email after {attempt + 1} attempts: {str(e)}")
                return False
                
            except Exception as e:
                logger.error(f"Unexpected error sending email: {str(e)}")
                return False
        
        return False
    
    def get_queue_size(self):
        """获取队列中待发送的邮件数量"""
        return self.queue.qsize()
    
    def is_empty(self):
        """检查队列是否为空"""
        return self.queue.empty()


# 全局邮件队列实例
_email_queue = None


def get_email_queue():
    """获取全局邮件队列实例"""
    global _email_queue
    if _email_queue is None:
        _email_queue = EmailQueue(delay_between_emails=2)
        _email_queue.start()
    return _email_queue


def send_email_async(subject, message, recipient_email, html_message=None, priority=5):
    """
    异步发送邮件（加入队列）
    
    Args:
        subject: 邮件主题
        message: 纯文本内容
        recipient_email: 收件人邮箱
        html_message: HTML 内容（可选）
        priority: 优先级（1-10，数字越小优先级越高）
    """
    email_queue = get_email_queue()
    email_queue.enqueue(subject, message, recipient_email, html_message, priority)
    logger.info(f"Email queued for async sending to {recipient_email}")


# 在应用启动时启动邮件队列
def start_email_queue():
    """启动邮件队列（在 AppConfig.ready() 中调用）"""
    get_email_queue()


# 在应用关闭时停止邮件队列
def stop_email_queue():
    """停止邮件队列"""
    global _email_queue
    if _email_queue:
        _email_queue.stop()
        _email_queue = None
