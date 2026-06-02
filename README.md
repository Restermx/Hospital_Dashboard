# Hospital Dashboard

一个可公开展示的医院运营决策支持仪表盘。该目录从原工程复制而来，
专门用于上传至 GitHub 并通过 Vercel 部署。

## 演示版特点

- 移除了账号登录、Cookie Session、用户角色和退出按钮。
- 保留七个可视化模块、13 个月份筛选和科室筛选。
- 使用仓库内的静态 JSON 快照，不依赖 Flask 服务或在线数据库。
- 保留本地快照导出脚本，便于以后刷新展示数据。

## 模块列表

1. 医院运营总览
2. 科室绩效分析
3. 患者流动态监测
4. 医疗质量指标预警
5. 物资库存管理
6. 财务收益分析
7. 数据治理与质量概览

## 本地运行

```powershell
npm install
npm run dev
```

访问 `http://127.0.0.1:5173/overview`。

## 构建检查

```powershell
npm test
python -m unittest discover -s tests -p "test_*.py" -v
npm run build
```

## 刷新静态快照

原工程的 SQLite 数据仓库和治理报告仅作为本地输入，不会复制到本仓库。
在本目录运行：

```powershell
python scripts\export_static_data.py `
  --db "..\fy_hospital_dw.db" `
  --raw-data-dir "..\FY_Hospital_Raw_Data"
```

脚本会重新生成 `public/data/` 下的 JSON 文件。提交这些 JSON 后，
Vercel 会在下一次部署时发布最新展示数据。

## 上传 GitHub

```powershell
git add .
git commit -m "feat: add static login-free dashboard demo"
git remote add origin <your-github-repository-url>
git push -u origin main
```

建议将仓库设为 Public，便于展示作品。仓库已通过 `.gitignore` 排除数据库、
原始数据、依赖目录、构建目录和本机日志。

## Vercel 部署

1. 在 Vercel 中导入该 GitHub 仓库。
2. Framework Preset 选择 `Vite`。
3. Build Command 使用 `npm run build`。
4. Output Directory 使用 `dist`。
5. 点击部署。

`vercel.json` 已加入 SPA 路由回退配置，因此直接访问
`/overview` 或其他模块路径也能正确打开页面。
