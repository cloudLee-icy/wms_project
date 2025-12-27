import pandas as pd
from django.http import HttpResponse
from datetime import datetime

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import ValidationError
from .models import Supplier, Product, Inventory, PurchaseOrder, StockTransaction
from .serializers import (
    SupplierSerializer, ProductSerializer, InventorySerializer, 
    PurchaseOrderSerializer, StockTransactionSerializer
)
from .services import inbound_product, outbound_product # 引入刚才写好的逻辑

class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.all().order_by('-created_at')
    serializer_class = PurchaseOrderSerializer

    # --- 动作 1: 批准订单 ---
    # POST /api/orders/{id}/approve/
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        order = self.get_object()
        
        if order.status != 'pending':
            return Response({'error': '只有待审核的订单才能批准'}, status=status.HTTP_400_BAD_REQUEST)
        
        order.status = 'approved'
        order.save()
        return Response({'status': 'success', 'message': f'订单 {order.po_id} 已批准，可通知供应商发货'})

    # --- 动作 2: 驳回订单 ---
    # POST /api/orders/{id}/reject/
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        order = self.get_object()
        
        if order.status != 'pending':
            return Response({'error': '只有待审核的订单才能驳回'}, status=status.HTTP_400_BAD_REQUEST)
            
        order.status = 'rejected'
        order.save()
        return Response({'status': 'success', 'message': f'订单 {order.po_id} 已驳回'})

class StockTransactionViewSet(viewsets.ReadOnlyModelViewSet): # 流水通常是只读的
    queryset = StockTransaction.objects.all().order_by('-transaction_time')
    serializer_class = StockTransactionSerializer

class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer

    # --- 核心功能：入库接口 ---
    # 访问地址: POST /api/inventory/inbound/
    @action(detail=False, methods=['post'])
    def inbound(self, request):
        # 1. 从请求中获取参数
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity')
        location = request.data.get('location_code')
        po_id = request.data.get('po_id') # <--- 新增: 获取采购单ID
        
        # 2. 调用业务逻辑

        # 获取当前登录的用户名 (如果没有登录，就是 'Anonymous')
        current_user = request.user.username if request.user.is_authenticated else 'Unknown'
        
        try:
            # 这里的 int(quantity) 可能会报错，简单起见先不做太复杂的校验
            inventory = inbound_product(
                product_id=product_id,
                quantity=int(quantity),
                location_code=location,
                purchase_order_id=po_id, # <--- 传给 Service
                operator_name=current_user  # <--- 修改这里：不再是 'API User'
            )
            return Response({
                'status': 'success',
                'message': f'入库成功，当前库存: {inventory.current_qty}'
            })
        except ValidationError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # --- 新增: 导出库存数据 ---
    # --- 新增：导出 Excel 接口 ---
    # 访问地址: GET /api/inventory/export/
    @action(detail=False, methods=['get'])
    def export(self, request):
        # A. 获取所有库存数据
        queryset = self.filter_queryset(self.get_queryset())
        
        # B. 整理成表格数据
        data = []
        for item in queryset:
            data.append({
                '商品名称': item.product.name,
                '规格': item.product.specification,
                '库位编号': item.location_code,
                '当前库存': item.current_qty,
                '安全库存': item.safety_stock,
                '状态': '⚠️ 库存不足' if item.current_qty < item.safety_stock else '✅ 充足'
            })
            
        # C. 使用 pandas 创建 DataFrame
        df = pd.DataFrame(data)
        
        # D. 设置 HTTP 响应头，告诉浏览器“这是个 Excel 文件，请下载”
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        filename = f'inventory_report_{datetime.now().strftime("%Y%m%d_%H%M")}.xlsx'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # E. 写入数据并返回
        df.to_excel(response, index=False, engine='openpyxl')
        return response

    # --- 新增：出库接口 ---
    # 访问地址: POST /api/inventory/outbound/
    @action(detail=False, methods=['post'])
    def outbound(self, request):
        # 1. 获取参数
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity')
        location = request.data.get('location_code')
        
        # 2. 调用出库逻辑 (需要从 services 导入 outbound_product)
        # 注意：你需要去文件头部修改导入语句，把 outbound_product 加进去！
        
        # 获取当前登录的用户名
        current_user = request.user.username if request.user.is_authenticated else 'Unknown'

        from .services import outbound_product 

        try:
            inventory = outbound_product(
                product_id=product_id,
                quantity=int(quantity),
                location_code=location,
                operator_name=current_user # <--- 修改这里：不再是 'API User'
            )
            return Response({
                'status': 'success',
                'message': f'出库成功，剩余库存: {inventory.current_qty}'
            })
        except ValidationError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)