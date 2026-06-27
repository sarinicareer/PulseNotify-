from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    AlertView,
    DeleteAlertView,
    FlightPriceView,
    AdminSummaryView,
)

urlpatterns = [

    path(
        "auth/register/",
        RegisterView.as_view()
    ),

    path(
        "auth/login/",
        LoginView.as_view()
    ),

    path(
        "alerts/",
        AlertView.as_view()
    ),

    path(
        "alerts/<int:id>/",
        DeleteAlertView.as_view()
    ),

    path(
        "flights/price/",
        FlightPriceView.as_view()
    ),

    path(
        "admin/summary/",
        AdminSummaryView.as_view()
    ),
]