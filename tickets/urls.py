from rest_framework.routers import SimpleRouter
from .views import TicketViewSet

# generate endpoints with REST
router = SimpleRouter()

router.register(
    "tickets",
    TicketViewSet,
    basename="ticket",
)

urlpatterns = router.urls