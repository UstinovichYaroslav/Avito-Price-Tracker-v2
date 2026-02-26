from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    
    path('search-queries/', views.search_queries, name='search_queries'),
    path('search-queries/create/', views.create_search_query, name='create_search_query'),
    path('search-queries/<int:pk>/edit/', views.edit_search_query, name='edit_search_query'),
    path('search-queries/<int:pk>/delete/', views.delete_search_query, name='delete_search_query'),
    path('search-queries/<int:pk>/check/', views.check_search_now, name='check_search_now'),
    
    path('ads/', views.ads_list, name='ads_list'),
    path('ads/<int:pk>/', views.ad_detail, name='ad_detail'),
    path('ads/<int:pk>/toggle-favorite/', views.toggle_favorite, name='toggle_favorite'),
    
    path('notifications/', views.notifications, name='notifications'),
]
