from django.urls import path
from . import views

app_name = "products"

urlpatterns = [
    path("store/", views.home_view, name="home"),
    path("watches/", views.product_list_view, name="product_list"),
    path("watches/men/", views.product_list_view, {"gender_filter": "MEN"}, name="men_watches"),
    path("watches/women/", views.product_list_view, {"gender_filter": "WOMEN"}, name="women_watches"),
    path("watches/<slug:slug>/", views.product_detail_view, name="product_detail"),
]
