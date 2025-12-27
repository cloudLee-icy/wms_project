from django.db import models
from django.utils import timezone

class Supplier(models.Model):
    """
    供应商信息
    """
    name = models.CharField(max_length=100, verbose_name="供应商名称")
    contact_info = models.CharField(max_length=200, blank=True, verbose_name="联系方式")
    address = models.TextField(blank=True, verbose_name="地址")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "供应商"
        verbose_name_plural = "供应商管理"


class Product(models.Model):
    """
    商品基础信息
    """
    name = models.CharField(max_length=100, verbose_name="商品名称")
    specification = models.CharField(max_length=100, blank=True, verbose_name="规格型号")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="参考单价")
    
    def __str__(self):
        return f"{self.name} ({self.specification})"

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = "商品管理"


class Inventory(models.Model):
    """
    库存表 (计划书核心表: inventory) [cite: 109]
    """
    product = models.OneToOneField(Product, on_delete=models.CASCADE, verbose_name="关联商品")
    location_code = models.CharField(max_length=50, verbose_name="库位编号")
    current_qty = models.IntegerField(default=0, verbose_name="当前库存数量")
    safety_stock = models.IntegerField(default=10, verbose_name="安全库存阈值") # [cite: 111]
    last_update_time = models.DateTimeField(auto_now=True, verbose_name="最后更新时间")

    def __str__(self):
        return f"{self.product.name} - 库存: {self.current_qty}"

    class Meta:
        verbose_name = "库存信息"
        verbose_name_plural = "库存管理"


class PurchaseOrder(models.Model):
    """
    采购订单表 (计划书核心表: purchase_order) [cite: 105]
    """
    STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已批准'),
        ('rejected', '已驳回'),
        ('completed', '已完成'),
    ]

    po_id = models.CharField(max_length=20, unique=True, verbose_name="订单编号") # [cite: 105]
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, verbose_name="供应商")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="采购商品")
    quantity = models.IntegerField(verbose_name="采购数量") # [cite: 106]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="订单状态") # [cite: 107]
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return f"{self.po_id} - {self.get_status_display()}"

    # ... (在 PurchaseOrder 类内部) ...

    def save(self, *args, **kwargs):
        # 如果没有订单号，自动生成一个 (格式: PO-年月日-时间戳后4位)
        if not self.po_id:
            import datetime
            now = datetime.datetime.now()
            # 这里的逻辑是简单的：PO + 年月日 + 微秒的最后几位，确保基本不重复
            self.po_id = f"PO-{now.strftime('%Y%m%d')}-{str(now.microsecond)[:4]}"
        super().save(*args, **kwargs)

    # ... (class Meta ...) ...
    
    class Meta:
        verbose_name = "采购订单"
        verbose_name_plural = "采购管理"


class StockTransaction(models.Model):
    """
    出入库记录表 (计划书核心表: stock_transaction) [cite: 112]
    """
    TYPE_CHOICES = [
        ('in', '入库'),
        ('out', '出库'),
    ]

    transaction_id = models.CharField(max_length=50, unique=True, verbose_name="交易流水号") # [cite: 112]
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="商品")
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name="交易类型") # [cite: 113]
    quantity = models.IntegerField(verbose_name="变动数量")
    related_order_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="关联单号") # [cite: 113]
    transaction_time = models.DateTimeField(default=timezone.now, verbose_name="操作时间") # [cite: 114]
    operator = models.CharField(max_length=50, default='system', verbose_name="操作人")

    def __str__(self):
        return f"{self.transaction_type} - {self.product.name} - {self.quantity}"

    class Meta:
        verbose_name = "出入库流水"
        verbose_name_plural = "出入库明细"