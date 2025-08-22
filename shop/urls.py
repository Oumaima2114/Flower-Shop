from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.FlowerListView.as_view(), name='flower_list'),
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:flower_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:flower_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('flower/<int:pk>/', views.FlowerDetailView.as_view(), name='flower_detail'),
    path('custom-bouquet/', views.CustomBouquetView.as_view(), name='custom_bouquet'),
    path('get-component-price/<int:component_id>/', views.get_component_price, name='get_component_price'),
    
    # URLs d'authentification
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('order/create/', views.order_create, name='order_create'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
] 