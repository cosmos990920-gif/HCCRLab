"""
Enhanced Reservation System API Documentation Generator
"""

from django.http import JsonResponse
from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


def get_enhanced_api_documentation():
    """Get comprehensive API documentation for enhanced reservation system"""
    
    documentation = {
        "title": "Enhanced Reservation System API",
        "version": "1.0.0",
        "description": "API endpoints for the enhanced reservation system with venues, workflow management, and computer rentals",
        "base_url": "/api/",
        "endpoints": {
            "venues": {
                "description": "Venue management for lab center locations",
                "endpoints": {
                    "GET /venues/": {
                        "description": "List all venues",
                        "parameters": {
                            "location_id": "Filter by location ID",
                            "available_only": "Show only available venues (true/false)"
                        },
                        "response_example": {
                            "count": 3,
                            "results": [
                                {
                                    "id": "uuid",
                                    "name": "Venue 1",
                                    "number": 1,
                                    "location_name": "Robotics Lab Center",
                                    "capacity": 2,
                                    "is_available": True,
                                    "usage_percentage": 50.0
                                }
                            ]
                        }
                    },
                    "POST /venues/check_availability/": {
                        "description": "Check venue availability for time range",
                        "authentication": "Required",
                        "request_body": {
                            "start_time": "2024-01-15T10:00:00Z",
                            "end_time": "2024-01-15T12:00:00Z",
                            "location_id": "uuid (optional)"
                        },
                        "response_example": {
                            "available_venues": [],
                            "total_available": 2
                        }
                    },
                    "GET /venues/usage_statistics/": {
                        "description": "Get venue usage statistics",
                        "authentication": "Required",
                        "response_example": {
                            "venue_statistics": [],
                            "total_venues": 3,
                            "active_venues": 3
                        }
                    },
                    "GET /venues/{id}/current_reservations/": {
                        "description": "Get current reservations for a venue",
                        "response_example": {
                            "venue": {},
                            "current_reservations": [],
                            "usage_percentage": 25.0
                        }
                    }
                }
            },
            "enhanced_reservations": {
                "description": "Enhanced reservation management with workflow support",
                "endpoints": {
                    "GET /enhanced-reservations/": {
                        "description": "List enhanced reservations",
                        "authentication": "Required",
                        "parameters": {
                            "workflow_status": "Filter by workflow status",
                            "venue": "Filter by venue ID",
                            "status": "Filter by reservation status"
                        },
                        "response_example": {
                            "count": 5,
                            "results": [
                                {
                                    "id": "uuid",
                                    "workflow_status": "approved",
                                    "device_name": "Robot ARM",
                                    "venue_name": "Venue 1",
                                    "workflow_progress": 100.0,
                                    "created_within_24h": True
                                }
                            ]
                        }
                    },
                    "POST /enhanced-reservations/": {
                        "description": "Create enhanced reservation",
                        "authentication": "Required",
                        "request_body": {
                            "device": "uuid",
                            "start_time": "2024-01-15T10:00:00Z",
                            "end_time": "2024-01-15T12:00:00Z",
                            "purpose": "Testing robotic arm calibration",
                            "venue": "uuid (optional)",
                            "priority": "normal"
                        }
                    },
                    "POST /enhanced-reservations/{id}/update_workflow_status/": {
                        "description": "Update workflow status",
                        "authentication": "Required",
                        "request_body": {
                            "new_status": "venue_selected",
                            "notes": "Optional notes"
                        }
                    },
                    "POST /enhanced-reservations/{id}/select_venue/": {
                        "description": "Select venue for reservation",
                        "authentication": "Required",
                        "request_body": {
                            "venue_id": "uuid"
                        }
                    },
                    "GET /enhanced-reservations/workflow_statistics/": {
                        "description": "Get workflow statistics",
                        "authentication": "Required",
                        "response_example": {
                            "workflow_status_counts": {
                                "pending_approval": 3,
                                "approved": 5,
                                "completed": 10
                            },
                            "time_compliance": {
                                "within_24h": 15,
                                "beyond_24h": 3,
                                "compliance_rate": 83.33
                            }
                        }
                    }
                }
            },
            "computer_rentals": {
                "description": "Computer rental management system",
                "endpoints": {
                    "GET /computer-rentals/": {
                        "description": "List computer rentals",
                        "authentication": "Required",
                        "parameters": {
                            "computer_type": "Filter by computer type",
                            "status": "Filter by rental status",
                            "start_date": "Filter by start date",
                            "end_date": "Filter by end date"
                        },
                        "response_example": {
                            "count": 8,
                            "results": [
                                {
                                    "id": "uuid",
                                    "computer_type": "laptop_advanced",
                                    "status": "active",
                                    "rental_duration_days": 7,
                                    "total_cost": "175.00",
                                    "is_overdue": False
                                }
                            ]
                        }
                    },
                    "POST /computer-rentals/": {
                        "description": "Create computer rental request",
                        "authentication": "Required",
                        "request_body": {
                            "computer_type": "laptop_advanced",
                            "start_date": "2024-01-15T09:00:00Z",
                            "end_date": "2024-01-22T17:00:00Z",
                            "purpose": "Machine learning research project",
                            "delivery_method": "pickup",
                            "specifications": {
                                "ram": "16GB",
                                "gpu": "NVIDIA RTX 3060"
                            }
                        }
                    },
                    "POST /computer-rentals/available_computers/": {
                        "description": "Check available computers",
                        "authentication": "Required",
                        "request_body": {
                            "start_date": "2024-01-15T09:00:00Z",
                            "end_date": "2024-01-22T17:00:00Z",
                            "computer_type": "laptop_advanced (optional)"
                        },
                        "response_example": {
                            "available_computers": [
                                {
                                    "computer_type": "laptop_advanced",
                                    "available_count": 3,
                                    "daily_rate": "25.00",
                                    "deposit": "200.00"
                                }
                            ]
                        }
                    },
                    "POST /computer-rentals/calculate_cost/": {
                        "description": "Calculate rental cost",
                        "authentication": "Required",
                        "request_body": {
                            "computer_type": "laptop_advanced",
                            "start_date": "2024-01-15T09:00:00Z",
                            "end_date": "2024-01-22T17:00:00Z"
                        },
                        "response_example": {
                            "cost_breakdown": {
                                "daily_rate": 25.00,
                                "rental_days": 7,
                                "subtotal": 175.00,
                                "deposit": 200.00
                            },
                            "total_amount_due": 375.00
                        }
                    },
                    "POST /computer-rentals/{id}/update_status/": {
                        "description": "Update rental status (admin only)",
                        "authentication": "Admin required",
                        "request_body": {
                            "status": "approved",
                            "admin_notes": "Approved for research project"
                        }
                    },
                    "GET /computer-rentals/rental_statistics/": {
                        "description": "Get rental statistics",
                        "authentication": "Required",
                        "response_example": {
                            "status_counts": {
                                "pending": 2,
                                "approved": 3,
                                "active": 5,
                                "returned": 8
                            },
                            "total_revenue": 2450.00,
                            "overdue_rentals": 1
                        }
                    }
                }
            },
            "locations": {
                "description": "Location management with floor plan support",
                "endpoints": {
                    "GET /locations/{id}/floor_plan/": {
                        "description": "Get floor plan and venue information",
                        "response_example": {
                            "location": {},
                            "floor_plan_image": "http://example.com/media/floor_plans/lab1.jpg",
                            "venues": [],
                            "total_venues": 3,
                            "available_venues": 2
                        }
                    },
                    "POST /locations/{id}/upload_floor_plan/": {
                        "description": "Upload floor plan image (admin only)",
                        "authentication": "Admin required",
                        "request_body": "multipart/form-data with floor_plan_image file"
                    },
                    "DELETE /locations/{id}/remove_floor_plan/": {
                        "description": "Remove floor plan image (admin only)",
                        "authentication": "Admin required"
                    },
                    "GET /locations/with_floor_plans/": {
                        "description": "Get locations that have floor plans",
                        "response_example": {
                            "locations_with_floor_plans": [],
                            "total_count": 2
                        }
                    }
                }
            }
        },
        "authentication": {
            "description": "Most endpoints require authentication",
            "methods": [
                "JWT Token (recommended)",
                "Session Authentication"
            ],
            "headers": {
                "Authorization": "Bearer <jwt_token>"
            }
        },
        "workflow_statuses": {
            "description": "Enhanced reservation workflow statuses",
            "statuses": [
                {
                    "key": "device_selected",
                    "name": "Device Selected",
                    "description": "User has selected a device"
                },
                {
                    "key": "info_filled",
                    "name": "Information Filled",
                    "description": "User has filled reservation information"
                },
                {
                    "key": "venue_selected",
                    "name": "Venue Selected",
                    "description": "User has selected a venue"
                },
                {
                    "key": "location_confirmed",
                    "name": "Location Confirmed",
                    "description": "User has confirmed the location"
                },
                {
                    "key": "pending_approval",
                    "name": "Pending Approval",
                    "description": "Waiting for staff approval"
                },
                {
                    "key": "approved",
                    "name": "Approved",
                    "description": "Reservation has been approved"
                },
                {
                    "key": "rejected",
                    "name": "Rejected",
                    "description": "Reservation has been rejected"
                },
                {
                    "key": "completed",
                    "name": "Completed",
                    "description": "Reservation has been completed"
                }
            ]
        },
        "computer_types": {
            "description": "Available computer types for rental",
            "types": [
                {
                    "key": "laptop_basic",
                    "name": "Basic Laptop",
                    "daily_rate": "15.00",
                    "deposit": "100.00"
                },
                {
                    "key": "laptop_advanced",
                    "name": "Advanced Laptop",
                    "daily_rate": "25.00",
                    "deposit": "200.00"
                },
                {
                    "key": "desktop_basic",
                    "name": "Basic Desktop",
                    "daily_rate": "20.00",
                    "deposit": "150.00"
                },
                {
                    "key": "desktop_workstation",
                    "name": "Workstation Desktop",
                    "daily_rate": "35.00",
                    "deposit": "300.00"
                },
                {
                    "key": "tablet",
                    "name": "Tablet",
                    "daily_rate": "12.00",
                    "deposit": "150.00"
                },
                {
                    "key": "chromebook",
                    "name": "Chromebook",
                    "daily_rate": "10.00",
                    "deposit": "80.00"
                }
            ]
        },
        "error_handling": {
            "description": "Standard HTTP status codes are used",
            "codes": {
                "200": "Success",
                "201": "Created",
                "400": "Bad Request - Invalid data",
                "401": "Unauthorized - Authentication required",
                "403": "Forbidden - Insufficient permissions",
                "404": "Not Found",
                "500": "Internal Server Error"
            }
        }
    }
    
    return documentation


@api_view(['GET'])
@permission_classes([AllowAny])
def enhanced_api_documentation(request):
    """API endpoint to get enhanced reservation system documentation"""
    docs = get_enhanced_api_documentation()
    return Response(docs)


def enhanced_api_docs_html(request):
    """HTML view for enhanced API documentation"""
    docs = get_enhanced_api_documentation()
    return render(request, 'api/enhanced_api_docs.html', {'docs': docs})


@api_view(['GET'])
@permission_classes([AllowAny])
def api_status(request):
    """Get API status and health information"""
    from django.db import connection
    from api.models import Venue, EnhancedReservation, ComputerRental
    
    try:
        # Test database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        # Get model counts
        venue_count = Venue.objects.count()
        enhanced_reservation_count = EnhancedReservation.objects.count()
        computer_rental_count = ComputerRental.objects.count()
        
        status_info = {
            "status": "healthy",
            "timestamp": timezone.now().isoformat(),
            "database": "connected",
            "models": {
                "venues": venue_count,
                "enhanced_reservations": enhanced_reservation_count,
                "computer_rentals": computer_rental_count
            },
            "features": {
                "venue_management": True,
                "enhanced_reservations": True,
                "computer_rentals": True,
                "floor_plans": True,
                "workflow_management": True
            }
        }
        
        return Response(status_info)
        
    except Exception as e:
        return Response({
            "status": "error",
            "timestamp": timezone.now().isoformat(),
            "error": str(e)
        }, status=500)