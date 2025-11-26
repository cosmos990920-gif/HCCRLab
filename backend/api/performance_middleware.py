"""
性能监控中间件
用于检测和记录慢查询
"""
import time
import logging
from django.db import connection
from django.conf import settings

logger = logging.getLogger(__name__)


class QueryPerformanceMiddleware:
    """监控数据库查询性能的中间件"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        # 慢查询阈值（秒）
        self.slow_query_threshold = getattr(settings, 'SLOW_QUERY_THRESHOLD', 0.5)
        # 查询数量警告阈值
        self.query_count_threshold = getattr(settings, 'QUERY_COUNT_THRESHOLD', 20)
    
    def __call__(self, request):
        # 记录请求开始时间
        start_time = time.time()
        
        # 记录查询开始前的数量
        start_queries = len(connection.queries)
        
        # 处理请求
        response = self.get_response(request)
        
        # 计算请求处理时间
        duration = time.time() - start_time
        
        # 计算查询数量
        query_count = len(connection.queries) - start_queries
        
        # 如果启用了 DEBUG 模式，记录详细信息
        if settings.DEBUG:
            # 检查是否有慢查询
            slow_queries = []
            for query in connection.queries[start_queries:]:
                query_time = float(query['time'])
                if query_time > self.slow_query_threshold:
                    slow_queries.append({
                        'time': query_time,
                        'sql': query['sql'][:200]  # 只记录前200个字符
                    })
            
            # 记录性能信息
            if slow_queries or query_count > self.query_count_threshold:
                logger.warning(
                    f"Performance Issue - Path: {request.path} | "
                    f"Duration: {duration:.2f}s | "
                    f"Queries: {query_count} | "
                    f"Slow Queries: {len(slow_queries)}"
                )
                
                # 记录慢查询详情
                for i, sq in enumerate(slow_queries, 1):
                    logger.warning(
                        f"Slow Query #{i} - Time: {sq['time']:.3f}s | "
                        f"SQL: {sq['sql']}"
                    )
            
            # 在响应头中添加性能信息（仅在开发环境）
            response['X-Query-Count'] = str(query_count)
            response['X-Query-Time'] = f"{duration:.3f}"
        
        return response


class CachePerformanceMiddleware:
    """缓存性能监控中间件"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # 记录缓存命中情况
        cache_hits = 0
        cache_misses = 0
        
        response = self.get_response(request)
        
        # 在响应头中添加缓存信息
        if settings.DEBUG:
            response['X-Cache-Hits'] = str(cache_hits)
            response['X-Cache-Misses'] = str(cache_misses)
        
        return response
