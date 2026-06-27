from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Count

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import ListCreateAPIView

from rest_framework_simplejwt.tokens import RefreshToken

from django.shortcuts import get_object_or_404

import random

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    PriceAlertSerializer,
)

from .models import (
    PriceAlert,
    NotificationLog,
)

from .permissions import IsAdminUser


# -----------------------------
# Register
# -----------------------------
class RegisterView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username exists"},
                status=400
            )

        user = serializer.save()

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "username": user.username,
                "role": user.profile.role,
                "access": str(refresh.access_token),
            },
            status=201,
        )


# -----------------------------
# Login
# -----------------------------
class LoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )

        if not user:
            return Response(
                {"error": "Invalid credentials"},
                status=401,
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "access": str(refresh.access_token)
            }
        )


# -----------------------------
# GET + POST Alerts
# -----------------------------
class AlertView(ListCreateAPIView):

    serializer_class = PriceAlertSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(
            user=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


# -----------------------------
# Delete Alert
# -----------------------------
class DeleteAlertView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, id):

        alert = get_object_or_404(
            PriceAlert,
            id=id,
        )

        if alert.user != request.user:
            return Response(status=404)

        alert.status = PriceAlert.Status.INACTIVE
        alert.save()

        return Response(
            {
                "status": "inactive"
            }
        )


# -----------------------------
# Mock Flight Prices
# -----------------------------
MOCK_PRICES = {
    "DEL-BOM": (3000, 7000),
    "BLR-HYD": (1500, 4000),
    "DEL-BLR": (4000, 9000),
    "BOM-GOA": (2000, 5000),
}


class FlightPriceView(APIView):

    authentication_classes = []
    permission_classes = []

    def get(self, request):

        route = request.GET.get("route", "")

        price_range = MOCK_PRICES.get(route)

        if not price_range:
            return Response(
                {"error": "Route not found"},
                status=404,
            )

        price = random.randint(*price_range)

        return Response(
            {
                "route": route,
                "price": price,
            }
        )


# -----------------------------
# Admin Summary
# -----------------------------
class AdminSummaryView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdminUser,
    ]

    def get(self, request):

        total_alerts = PriceAlert.objects.count()

        active_alerts = PriceAlert.objects.filter(
            status=PriceAlert.Status.ACTIVE
        ).count()

        triggered_alerts = PriceAlert.objects.filter(
            status=PriceAlert.Status.TRIGGERED
        ).count()

        total_notifications = NotificationLog.objects.aggregate(
            total=Count("id")
        )["total"]

        top_routes = (
            PriceAlert.objects
            .values("origin", "destination")
            .annotate(alert_count=Count("id"))
            .order_by("-alert_count")
        )

        return Response(
            {
                "total_alerts": total_alerts,
                "active_alerts": active_alerts,
                "triggered_alerts": triggered_alerts,
                "total_notifications": total_notifications,
                "top_routes": [
                    {
                        "route": f"{route['origin']}-{route['destination']}",
                        "alert_count": route["alert_count"],
                    }
                    for route in top_routes
                ],
            }
        )