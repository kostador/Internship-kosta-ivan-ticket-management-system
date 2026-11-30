from rest_framework.routers import SimpleRouter
from .views import SprintViewSet

# generate endpoints with REST
router = SimpleRouter()

router.register(
    "sprints",
    SprintViewSet,
    basename="sprint",
)

urlpatterns = router.urls