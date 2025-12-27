import uuid  # --- 新增: 引入 uuid 库 ---
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Product, Inventory, StockTransaction, PurchaseOrder

def inbound_product(product_id, quantity, location_code, operator_name='system', purchase_order_id=None):
    """
    执行入库操作 (升级版: 支持关联采购单)
    """
    if quantity <= 0:
        raise ValidationError("入库数量必须大于 0")

    with transaction.atomic():
        # 1. 如果关联了采购单，先进行“安检”
        related_order = None
        if purchase_order_id:
            try:
                related_order = PurchaseOrder.objects.select_for_update().get(id=purchase_order_id)
                
                # 校验 A: 状态必须是 'approved' (已批准)
                if related_order.status != 'approved':
                    raise ValidationError(f"采购单 {related_order.po_id} 状态为 {related_order.get_status_display()}，无法入库")
                
                # 校验 B: 入库商品必须和采购单一致
                if related_order.product.id != int(product_id):
                    raise ValidationError("入库商品与采购单指定商品不一致")

            except PurchaseOrder.DoesNotExist:
                raise ValidationError("指定的采购单不存在")

        # 2. 获取商品 (常规流程)
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise ValidationError(f"商品 ID {product_id} 不存在")

        # 3. 更新库存
        inventory, created = Inventory.objects.get_or_create(
            product=product,
            location_code=location_code,
            defaults={'current_qty': 0}
        )
        inventory.current_qty += quantity
        inventory.save()

        # 4. 生成流水号
        unique_id = uuid.uuid4().hex[:8].upper()
        tx_id = f"IN-{unique_id}"

        # 5. 创建流水记录 (记录关联的采购单号)
        # 如果有采购单，记录它的 PO号；如果没有，留空
        po_code = related_order.po_id if related_order else None
        
        StockTransaction.objects.create(
            transaction_id=tx_id,
            product=product,
            transaction_type='in',
            quantity=quantity,
            related_order_id=po_code, # <--- 这里记录采购单号
            operator=operator_name
        )

        # 6. 【关键一步】如果是关联采购单入库，自动把订单完结
        if related_order:
            related_order.status = 'completed'
            related_order.save()
            print(f"✅ 采购单 {related_order.po_id} 已自动核销")

        print(f"✅ 入库成功: {product.name} +{quantity}")
        return inventory

def outbound_product(product_id, quantity, location_code, operator_name='system', related_order_id=None):
    """
    执行出库操作
    1. 校验库存充足性
    2. 扣减库存
    3. 创建出库流水
    """
    if quantity <= 0:
        raise ValidationError("出库数量必须大于 0")

    with transaction.atomic():
        # 1. 查询库存 (使用 select_for_update 锁住这行数据，防止多个人同时出库导致负库存)
        try:
            inventory = Inventory.objects.select_for_update().get(
                product_id=product_id, 
                location_code=location_code
            )
        except Inventory.DoesNotExist:
            raise ValidationError(f"在库位 {location_code} 找不到该商品的库存记录")

        # 2. 核心校验：库存够不够？
        if inventory.current_qty < quantity:
            raise ValidationError(
                f"库存不足！当前库存: {inventory.current_qty}, 试图出库: {quantity}"
            )

        # 3. 扣减库存
        inventory.current_qty -= quantity
        inventory.save()

        # 4. 生成流水号
        unique_id = uuid.uuid4().hex[:8].upper()
        tx_id = f"OUT-{unique_id}"

        # 5. 创建流水记录
        StockTransaction.objects.create(
            transaction_id=tx_id,
            product=inventory.product,
            transaction_type='out', # 出库
            quantity=quantity,
            related_order_id=related_order_id,
            operator=operator_name
        )

        print(f"✅ 出库成功: {inventory.product.name} -{quantity} (剩余: {inventory.current_qty})")
        return inventory