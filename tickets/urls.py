from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import TicketViewSet
from .views import UserTicketListView


# generate endpoints with REST
router = SimpleRouter()

router.register(
    "tickets",
    TicketViewSet,
    basename="ticket",
)

urlpatterns = router.urls + [
    path(
        "users/<int:user_id>/tickets/",
        UserTicketListView.as_view(),
        name="user-tickets",
    ),
]