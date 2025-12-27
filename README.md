# **📦 仓库管理系统 (WMS) - 永远18小组**

基于 Python Django + DRF 的现代化仓库管理系统，专注于解决中小型仓库的“收-管-发”核心业务痛点。

## **📖 项目背景**

本项目是软件工程案例课程的实践任务。我们采用 **瀑布模型** 开发，旨在构建一个流程规范、数据准确的仓库管理平台。系统实现了从采购申请、审批、到货入库到销售出库的全流程闭环管理。

## **✨ 核心功能模块**

### **1. 🛒 采购管理 (Purchase)**

* **电子化申请**：支持生成标准采购订单，订单号自动生成（格式：`PO-YYYYMMDD-XXXX`）。  
* **审批流转**：  
  * 提交申请 -> 状态 `Pending`
  * 经理审批 -> 状态 `Approved` (或驳回 `Rejected`)  
* **自动核销**：入库时关联采购单 ID，系统自动校验商品一致性，并将订单状态更新为“已完成”。

### **2. 🏭 入库管理 (Inbound)**

* **智能入库**：支持“凭单入库”和“直接入库”两种模式。  
* **库存合并**：相同库位、相同商品自动累加库存数量。  
* **操作审计**：系统自动记录实际操作人员（记录 `request.user`，而非硬编码）。  
* **事务安全**：保证库存更新与流水记录的原子性。

### **3. 🚚 出库管理 (Outbound)**

* **库存校验**：出库时自动检查库存充足性，防止超卖（负库存）。  
* **并发锁**：使用数据库行级锁 (`select_for_update`)，防止多人在同一毫秒出库导致的数据错误。  
* **流水追踪**：自动生成 `OUT-XXXX` 出库流水，支持追溯每一笔物资去向。

### **4. 📊 报表与数据 (Inventory & Reports)**

* **实时库存**：随时查看各库位商品的当前数量及安全库存阈值。  
* **状态预警**：自动标记库存不足的商品。  
* **Excel 导出**：支持一键导出当前库存清单 (`.xlsx`)，方便进行盘点对账。

## **🛠️ 技术栈**

| 模块 | 技术选型 | 说明 |  
|---|---|---|
| 后端语言 | Python 3.10 | 核心开发语言 |  
| Web 框架 | Django 5.2 | 提供 ORM、Admin 和路由支持 |  
| API 框架 | Django REST Framework | 构建 RESTful API 接口 |  
| 数据处理 | Pandas & OpenPyxl | 处理 Excel 报表导出 |  
| 数据库 | SQLite (Dev) / MySQL (Prod) | 数据持久化存储 |  
| 前端界面 | Django Admin | 现成的后台管理系统 (无需 Vue 开发) |

## **🚀 本地部署指南 (Quick Start)**

如果你下载了本项目，请按照以下步骤在本地运行：

### **1. 克隆项目**

```bash
git clone https://github.com/cloudLee-icy/wms_project.git
cd wms_project
```

### **2. 环境配置**

推荐使用 Conda 创建独立环境：
```bash
conda create -n wms_env python=3.10  
conda activate wms_env
```

### **3. 安装依赖**

```bash
pip install -r requirements.txt
```

### **4. 初始化数据库**

**重要**：出于安全考虑，数据库文件未上传到 GitHub。你需要初始化本地数据库：

1. 生成数据库表结构  
```bash
python manage.py migrate
```

2. 创建超级管理员账号 (务必记住密码，用于登录后台)  
```bash
python manage.py createsuperuser
```

### **5. 启动服务器**

```bash
python manage.py runserver
```

启动成功后，请访问：

* **API 根目录**: <http://127.0.0.1:8000/api/>  
* **后台管理系统**: <http://127.0.0.1:8000/admin/>

## **📝 API 接口测试示例**

你可以使用 Postman 或浏览器控制台 (`F12 -> Console`) 进行测试。

### **场景 1：提交采购申请**

**POST** `/api/orders/`
```json
{  
    "supplier": 1,  
    "product": 1,  
    "quantity": 50  
}
```

### **场景 2：关联采购单入库 (核心功能)**

**POST** `/api/inventory/inbound/`
```json
{  
    "product_id": 1,  
    "quantity": 50,  
    "location_code": "A-01",  
    "po_id": 1  
}
```

**注意**：只有当 `po_id` 对应的采购单状态为 approved 时，入库才会成功。

### **场景 3：导出库存报表**

直接在浏览器访问： <http://127.0.0.1:8000/api/inventory/export/> (系统将自动下载 .xlsx 文件)

## **👥 团队成员 (forever-18)**

| 姓名 | 角色 | 负责模块 |  
|---|---|---|
| 萧贻程 | 项目经理 | 需求分析、库存管理模块 |  
| 林宏宇 | 开发人员 | 入库/出库模块、系统设计 |  
| 李宇航 | 测试人员 | 采购模块、配置管理 |

## **📄 License**

本软件遵循 MIT 开源协议。