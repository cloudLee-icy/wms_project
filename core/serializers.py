from rest_framework import serializers
from .models import Supplier, Product, Inventory, PurchaseOrder, StockTransaction

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True) # 方便前端直接看名字
    
    class Meta:
        model = Inventory
        fields = '__all__'

class PurchaseOrderSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = '__all__'

        # --- 新增下面这行: 告诉 DRF，po_id 是只读的，不用客户端填 ---
        extra_kwargs = {
            'po_id': {'read_only': True},
            'status': {'read_only': True} # 顺便把状态也设为只读，初始必须是 pending
        }

class StockTransactionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = StockTransaction
        fields = '__all__'