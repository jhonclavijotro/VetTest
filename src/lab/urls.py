from django.urls import path
from . import views

app_name = 'lab'

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order_list'),
    path('create/', views.OrderCreateView.as_view(), name='order_create'),
    path('detail/<str:order_number>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('worklist/', views.LabWorklistView.as_view(), name='worklist'),
    path('test-order/<int:pk>/update-status/', views.update_test_status, name='update_test_status'),
    path('test-order/<int:pk>/upload-result/', views.TestOrderResultUploadView.as_view(), name='upload_result'),
    path('results/download/<int:pk>/', views.download_results_pdf, name='download_results'),
]
