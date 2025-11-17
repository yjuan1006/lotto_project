from django.urls import path
from . import views

app_name = "lotto" 

urlpatterns = [
    path("", views.home, name="home"),
    path("buy/", views.buy_ticket, name="buy_ticket"),
    path("my/", views.my_tickets, name="my_tickets"),
    path("results/", views.check_results, name="results"),
    path("signup/", views.signup, name="signup"), 
]
