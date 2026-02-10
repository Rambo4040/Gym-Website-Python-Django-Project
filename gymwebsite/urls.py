"""
URL configuration for gymwebsite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from gymapp.views import home,join,update_quantity, add_to_cart, video_view, homepage
from django.conf.urls.static import static
from django.conf import  settings
from gymapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('homepage/', homepage.as_view(), name="homepage"),
    path('home/', home.as_view(), name="home"),
    path('video/', video_view, name='video'),
    path('join/', views.join, name="join"),
    path('login/', views.login, name='login'),
    path('pricing/', views.pricing, name="pricing"),
    path('cards/<str:type>/', views.get_cards, name='get_cards'),
    path('packages/', views.membership_view, name='membership_view'),
    path('add-to-cart/card/<int:item_id>/', add_to_cart, {'item_type': 'card'}, name='add_card_to_cart'),
    path('add-to-cart/feature/<int:item_id>/', add_to_cart, {'item_type': 'feature'}, name='add_feature_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('remove_feature/<int:feature_id>/', views.remove_feature_from_cart, name='remove_feature_from_cart'),
    path('add-online-training/', views.add_online_training, name='add_online_training'),
    path('update_quantity/<int:cart_id>/<str:action>/', update_quantity, name='update_quantity'),
    path('fitnessathome/', views.fitnessathome, name='fitnessathome'),
    path('summary/', views.summary_view, name='summary'),
    path('placeorder/', views.placeorder, name="placeorder"),
    path('add-review/', views.add_review, name='add_review'),
    path('reviews-list/', views.reviews_list, name='reviews_list'),
    path('success/', views.success, name='sucsess'),
    path('profile/', views.profile_view, name='profile_view'),
    path('order-history/', views.order_history, name='order_history'),
    
    path('logout/', views.logout, name="logout")
]



if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)