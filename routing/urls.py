from django.urls import path

from .views import health_check, route_plan

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('route/', route_plan, name='route-plan'),
]