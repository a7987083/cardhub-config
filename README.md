# CardHub 商城配置

在 Pages CMS 中编辑 **商品管理、分类管理、商城公告**。商品和分类各自一条一个 JSON 文件。

- `products/`：商品独立配置。排序值越小越靠前，分类从管理列表选择。
- `categories/`：分类独立配置。修改显示名无需改商品；删除分类前请先移动商品。
- `settings.json`：公告。
- `store.json`：由 GitHub Actions 自动生成，商城仍读取原地址。不要手动编辑生成文件。
- `scripts/build-store.py`：校验并汇总数据。失败时不覆盖原有商城列表，请在 Actions 查看错误。

保存配置后等待 Actions 成功，重新打开商城或点击刷新。这里仅管理公开商品展示数据，不保存订单、支付信息或卡密。
