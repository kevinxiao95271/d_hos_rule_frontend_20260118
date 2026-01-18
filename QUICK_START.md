# 快速启动指南

## 前提条件

- ✅ 后端服务已启动（端口 4101）
- ✅ Node.js 16+ 已安装
- ✅ npm 8+ 已安装

## 5分钟快速启动

### 步骤1: 安装依赖（首次运行）

```bash
npm install
```

等待依赖安装完成（约1-2分钟）

### 步骤2: 启动开发服务器

```bash
npm run dev
```

看到以下输出表示启动成功：
```
VITE v5.4.21  ready in 1009 ms
➜  Local:   http://localhost:4103/
```

### 步骤3: 访问系统

在浏览器中打开: **http://localhost:4103**

## 快速测试

### 测试1: 查看规则列表
1. 点击左侧菜单"规则管理"
2. 查看规则列表

### 测试2: 单个病案质控
1. 点击左侧菜单"单个质控"
2. 输入: A48=`19079841`, A49=`1`
3. 点击"开始质控"
4. 查看结果

### 测试3: 批量质控
1. 点击左侧菜单"批量质控"
2. 选择"按年"，年份选择 `2020`
3. 点击"开始批量质控"
4. 等待完成后，点击"查看结果"

### 测试4: 规则试运行
1. 点击左侧菜单"规则管理"
2. 点击任意规则的"试运行"按钮
3. 输入测试数据: 年份=`2020`, 月份=`1`
4. 点击"开始试运行"
5. 查看测试结果

## 常用命令

```bash
# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览生产版本
npm run preview
```

## 端口说明

- **前端**: http://localhost:4103
- **后端**: http://localhost:4101
- **后端API文档**: http://localhost:4101/swagger-ui/index.html

## 故障排除

### 问题1: 端口被占用
```bash
# Windows查看端口占用
netstat -ano | findstr :4103

# 结束进程
taskkill /PID <进程ID> /F
```

### 问题2: 无法连接后端
- 检查后端服务是否启动
- 访问 http://localhost:4101/swagger-ui/index.html 验证

### 问题3: 依赖安装失败
```bash
# 清除缓存重新安装
rm -rf node_modules package-lock.json
npm install
```

## 下一步

- 📖 阅读 [README.md](README.md) 了解项目详情
- 📖 阅读 [TEST_GUIDE.md](TEST_GUIDE.md) 了解测试指南
- 📖 阅读 [DEPLOYMENT.md](DEPLOYMENT.md) 了解部署方法
- 📖 阅读 [RULE_MANAGEMENT_GUIDE.md](RULE_MANAGEMENT_GUIDE.md) 了解规则管理

## 技术支持

如有问题，请查看相关文档或联系开发团队。

---

**祝使用愉快！** 🎉
