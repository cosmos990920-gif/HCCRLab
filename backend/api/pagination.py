from rest_framework.pagination import PageNumberPagination, CursorPagination
from rest_framework.response import Response
from django.core.paginator import Paginator
from django.core.cache import cache
import hashlib
import json


class OptimizedPaginator(Paginator):
    """
    Custom paginator with caching for count queries
    """
    
    def __init__(self, object_list, per_page, orphans=0, allow_empty_first_page=True, cache_timeout=300):
        super().__init__(object_list, per_page, orphans, allow_empty_first_page)
        self.cache_timeout = cache_timeout
    
    @property
    def count(self):
        """
        Cache the count query result to avoid expensive COUNT operations
        """
        if not hasattr(self, '_count'):
            # Generate cache key based on queryset
            cache_key = self._get_count_cache_key()
            cached_count = cache.get(cache_key)
            
            if cached_count is not None:
                self._count = cached_count
            else:
                self._count = super().count
                cache.set(cache_key, self._count, self.cache_timeout)
        
        return self._count
    
    def _get_count_cache_key(self):
        """Generate cache key for count query"""
        # Create a hash of the queryset SQL to use as cache key
        query_hash = hashlib.md5(str(self.object_list.query).encode()).hexdigest()
        return f"paginator_count:{query_hash}"


class StandardResultsSetPagination(PageNumberPagination):
    """
    Enhanced pagination class with caching and performance optimizations
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    django_paginator_class = OptimizedPaginator
    
    def get_paginated_response(self, data):
        """
        Enhanced response with additional metadata
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'page_size': self.get_page_size(self.request),
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'has_next': self.page.has_next(),
            'has_previous': self.page.has_previous(),
            'start_index': self.page.start_index(),
            'end_index': self.page.end_index(),
            'results': data
        })
    
    def get_page_size(self, request):
        """
        Get page size with validation
        """
        if self.page_size_query_param:
            try:
                page_size = int(request.query_params[self.page_size_query_param])
                if page_size > 0:
                    return min(page_size, self.max_page_size)
            except (KeyError, ValueError):
                pass
        return self.page_size


class LargeResultsSetPagination(PageNumberPagination):
    """
    Optimized pagination class for large datasets with cursor-like behavior
    """
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200
    django_paginator_class = OptimizedPaginator
    
    def get_paginated_response(self, data):
        """
        Enhanced response for large datasets
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'page_size': self.get_page_size(self.request),
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'has_next': self.page.has_next(),
            'has_previous': self.page.has_previous(),
            'start_index': self.page.start_index(),
            'end_index': self.page.end_index(),
            'results': data,
            'performance_info': {
                'page_load_optimized': True,
                'cached_count': hasattr(self.page.paginator, '_count')
            }
        })


class CursorBasedPagination(CursorPagination):
    """
    Cursor-based pagination for real-time data and infinite scroll
    Provides consistent performance regardless of dataset size
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    ordering = '-created_at'  # Default ordering
    cursor_query_param = 'cursor'
    
    def get_paginated_response(self, data):
        """
        Enhanced cursor pagination response
        """
        return Response({
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'page_size': self.get_page_size(self.request),
            'results': data,
            'pagination_type': 'cursor',
            'has_next': self.has_next,
            'has_previous': self.has_previous,
        })


class AnalyticsPagination(PageNumberPagination):
    """
    Specialized pagination for analytics and reporting data
    """
    page_size = 100
    page_size_query_param = 'page_size'
    max_page_size = 1000
    django_paginator_class = OptimizedPaginator
    
    def get_paginated_response(self, data):
        """
        Analytics-focused response format
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'page_size': self.get_page_size(self.request),
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'results': data,
            'analytics_metadata': {
                'total_records': self.page.paginator.count,
                'records_per_page': self.get_page_size(self.request),
                'current_range': f"{self.page.start_index()}-{self.page.end_index()}",
                'is_last_page': not self.page.has_next(),
            }
        })


class SmallResultsSetPagination(PageNumberPagination):
    """
    Pagination for small datasets (categories, locations, etc.)
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50
    
    def get_paginated_response(self, data):
        """
        Simple response for small datasets
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })


class InfiniteScrollPagination(CursorPagination):
    """
    Optimized pagination for infinite scroll interfaces
    """
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 50
    ordering = '-created_at'
    
    def get_paginated_response(self, data):
        """
        Infinite scroll response format
        """
        return Response({
            'next_cursor': self.get_next_link(),
            'previous_cursor': self.get_previous_link(),
            'has_more': self.has_next,
            'results': data,
            'loaded_count': len(data),
        })


class PaginationMixin:
    """
    Mixin to dynamically choose pagination class based on request parameters
    """
    
    def get_pagination_class(self):
        """
        Choose pagination class based on request parameters or dataset size
        """
        # Check for cursor pagination request
        if self.request.query_params.get('cursor'):
            return CursorBasedPagination
        
        # Check for infinite scroll
        if self.request.query_params.get('infinite_scroll') == 'true':
            return InfiniteScrollPagination
        
        # Check for analytics request
        if self.request.query_params.get('analytics') == 'true':
            return AnalyticsPagination
        
        # Estimate dataset size and choose appropriate pagination
        queryset = self.get_queryset()
        
        # For small datasets, use simple pagination
        if hasattr(queryset.model, '_meta') and queryset.model._meta.db_table in ['api_device_category', 'api_location']:
            return SmallResultsSetPagination
        
        # For large datasets, use optimized pagination
        page_size = int(self.request.query_params.get('page_size', 20))
        if page_size > 50:
            return LargeResultsSetPagination
        
        # Default to standard pagination
        return StandardResultsSetPagination
    
    @property
    def paginator(self):
        """
        Override paginator to use dynamic pagination class
        """
        if not hasattr(self, '_paginator'):
            pagination_class = self.get_pagination_class()
            self._paginator = pagination_class()
        return self._paginator


class OptimizedPaginationMixin:
    """
    Mixin that provides optimized pagination with query optimization
    """
    
    def paginate_queryset(self, queryset):
        """
        Override to add query optimizations before pagination
        """
        # Apply select_related and prefetch_related optimizations
        if hasattr(self, 'optimize_queryset'):
            queryset = self.optimize_queryset(queryset)
        
        # Use parent pagination
        return super().paginate_queryset(queryset)
    
    def optimize_queryset(self, queryset):
        """
        Override in subclasses to add model-specific optimizations
        """
        return queryset