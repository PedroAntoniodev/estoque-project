from rest_framework import routers
from .views import ProductViewSet, StockMovementViewSet

router = routers.DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'movements', StockMovementViewSet)

urlpatterns = router.urls
