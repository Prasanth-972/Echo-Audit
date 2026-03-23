from django.urls import path
from .views import upload_file, dashboard, download_report, landing_page
from .views import register_view, verify_report, blockchain_status

urlpatterns = [
    path('', landing_page, name='landing'),
    path('upload/', upload_file, name='upload'),
    path('dashboard/', dashboard, name='dashboard'),
    path('download-report/', download_report, name='download_report'),
    path('register/', register_view, name='register'),
    path('verify-report/', verify_report, name='verify_report'),
    path('blockchain-status/', blockchain_status, name='blockchain_status'),
]