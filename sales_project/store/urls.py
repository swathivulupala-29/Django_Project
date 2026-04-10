from django.urls import path
from . import views
from .views import store,add_to_cart,cart,orders,place_order
urlpatterns = [
    path('', store, name='store'),
    path('', views.store, name='store'),
    path('add/<int:id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('place-order/', place_order, name='place_order'),
    path('orders/', orders, name='orders'),
]

from django.contrib.auth import views as auth_views

urlpatterns += [
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

]



