from django.urls import path

from . import views


app_name = 'preview'

urlpatterns = [
    path('catalog/', views.catalog, name='catalog'),
    path('cart/', views.cart, name='cart'),
    path('order/', views.order, name='order'),
    path('hours/', views.hours, name='hours'),
    path('listed/catalog/', views.listed_catalog, name='listed_catalog'),
    path('listed/cart/', views.listed_cart, name='listed_cart'),
    path('listed/order/', views.listed_order, name='listed_order'),
]
