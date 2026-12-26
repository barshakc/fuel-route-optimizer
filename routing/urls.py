from django.urls import path

from .views import health_check, route_plan, route_map

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('route/', route_plan, name='route-plan'),
    path('map/', route_map, name='route-map'),
]