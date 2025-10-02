from django.urls import path
from . import views


urlpatterns = [
    path('', views.index, name='index'),
    path('result/', views.result, name='result'),
    path('<int:pk>', views.PositionDetailView.as_view(), name='position_detail'),
    path('search/', views.search_suggestions, name='search_suggestions'),
    
    path('api/filter-options/', views.get_filter_options, name='filter_options'),
    path('api/models/', views.get_models_by_filters, name='models_by_filters'),
]
