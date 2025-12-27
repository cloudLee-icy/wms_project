from django.contrib import admin
from .models import Supplier, Product, Inventory, PurchaseOrder, StockTransaction

# 自定义后台显示样式，让数据更直观

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_info', 'address')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'specification', 'unit_price')
    search_fields = ('name',)

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'location_code', 'current_qty', 'safety_stock', 'last_update_time')
    list_filter = ('location_code',)
    # 库存通常由系统自动更新，为了演示方便我们允许在后台改，但实际业务中应限制

@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('po_id', 'supplier', 'product', 'quantity', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    date_hierarchy = 'created_at'

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'transaction_type', 'product', 'quantity', 'related_order_id', 'transaction_time', 'operator')
    list_filter = ('transaction_type', 'transaction_time', 'operator')
    date_hierarchy = 'transaction_time'