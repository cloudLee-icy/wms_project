from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SupplierViewSet, ProductViewSet, InventoryViewSet, 
    PurchaseOrderViewSet, StockTransactionViewSet
)

router = DefaultRouter()
router.register(r'suppliers', SupplierViewSet)
router.register(r'products', ProductViewSet)
router.register(r'inventory', InventoryViewSet) # 这里会自动生成 inventory/inbound/
router.register(r'orders', PurchaseOrderViewSet)
router.register(r'transactions', StockTransactionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]