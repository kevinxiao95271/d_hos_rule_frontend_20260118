# 医疗病案质控系统 - 部署和使用说明

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户浏览器                              │
│              http://localhost:4103                       │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │ HTTP请求
                      ▼
┌─────────────────────────────────────────────────────────┐
│              Vue 3 前端应用 (端口4103)                     │
│  ┌─────────────────────────────────────────────────┐   │
│  │  规则管理  │  单个质控  │  批量质控  │  统计分析  │   │
│  └─────────────────────────────────────────────────┘   │
│                      │                                   │
│                      │ Axios HTTP                        │
│                      ▼                                   │
│              Vite Proxy (/api -> 4101)                  │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │ 代理转发
                      ▼
┌─────────────────────────────────────────────────────────┐
│           Spring Boot 后端服务 (端口4101)                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │  规则引擎  │  质控检查  │  结果管理  │  统计分析  │   │
│  └─────────────────────────────────────────────────┘   │
│                      │                                   │
│                      │ JDBC                              │
│                      ▼                                   │
│              MySQL 数据库                                │
│         (d_mr, d_mr_other, qc_rules等)                  │
└─────────────────────────────────────────────────────────┘
```

## 环境要求

### 后端
- Java 8 或更高版本
- MySQL 5.7 或更高版本
- Maven 3.6+

### 前端
- Node.js 16+ 
- npm 8+

## 安装步骤

### 1. 后端部署

#### 1.1 数据库准备
```sql
-- 创建数据库
CREATE DATABASE medical_qc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 导入表结构和数据
-- 运行 init_kiro_tables.sql
-- 运行 init_rules.py 初始化规则
```

#### 1.2 配置后端
编辑 `application.yml`:
```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/medical_qc
    username: your_username
    password: your_password
```

#### 1.3 启动后端服务
```bash
# 使用Maven启动
mvn spring-boot:run

# 或使用打包好的JAR
java -jar qc-system-1.0.0.jar
```

后端服务将在 http://localhost:4101 启动

验证后端：访问 http://localhost:4101/swagger-ui/index.html

### 2. 前端部署

#### 2.1 安装依赖
```bash
cd kiro_rule_frontend_20260116
npm install
```

#### 2.2 启动开发服务器
```bash
npm run dev
```

前端服务将在 http://localhost:4103 启动

#### 2.3 构建生产版本
```bash
npm run build
```

构建产物在 `dist/` 目录

## 配置说明

### 前端配置 (vite.config.js)

```javascript
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 4103,              // 前端端口
    proxy: {
      '/api': {
        target: 'http://localhost:4101',  // 后端地址
        changeOrigin: true
      }
    }
  }
})
```

### API配置 (src/api/index.js)

```javascript
const api = axios.create({
  baseURL: '/api/qc',      // API基础路径
  timeout: 30000           // 请求超时时间
})
```

## 使用指南

### 访问系统

1. 确保后端服务已启动（端口4101）
2. 确保前端服务已启动（端口4103）
3. 浏览器访问: http://localhost:4103

### 功能模块

#### 1. 规则管理
- 查看所有质控规则
- 按字段编码搜索
- 按关键词搜索
- 查看规则详情（类型、扣分、说明）

#### 2. 单个质控
- 输入病案号（A48）和住院次数（A49）
- 执行质控检查
- 查看得分和缺陷详情
- 按字段分组查看缺陷

#### 3. 批量质控
- 选择时间范围（年/季度/月）
- 执行批量质控
- 查看汇总统计
- 查看病案明细列表
- 查看单个病案详情

#### 4. 统计分析
- 按年统计
- 按季度统计
- 按月统计
- 查看平均缺陷和平均得分

## 测试数据

系统中包含以下测试数据：

### 病案数据
- 2020年有病案数据（推荐测试）
- 2023年有病案数据（推荐测试）

### 测试病案
```
病案1: A48=19079841, A49=1
病案2: A48=20004836, A49=1
```

### 测试场景

#### 场景1: 单个病案质控
```
1. 进入"单个质控"
2. 输入: A48=19079841, A49=1
3. 点击"开始质控"
4. 查看结果
```

#### 场景2: 2020年1月批量质控
```
1. 进入"批量质控"
2. 选择"按月"
3. 选择年份: 2020
4. 选择月份: 1月
5. 点击"开始批量质控"
6. 点击"查看结果"
7. 查看病案明细
```

#### 场景3: 2023年统计分析
```
1. 进入"统计分析"
2. 选择"按年统计"
3. 选择年份: 2023
4. 点击"查询"
5. 查看统计结果
```

## API测试

### 使用Python测试脚本
```bash
python test_frontend_api.py
```

### 使用curl测试
```bash
# 测试获取规则
curl http://localhost:4101/api/qc/rules

# 测试单个质控
curl -X POST "http://localhost:4101/api/qc/check/single?a48=19079841&a49=1"

# 测试批量质控
curl -X POST "http://localhost:4101/api/qc/check/batch" \
  -H "Content-Type: application/json" \
  -d '{"periodType":"year","year":2020}'
```

### 使用Swagger测试
访问 http://localhost:4101/swagger-ui/index.html 进行在线测试

## 常见问题

### Q1: 前端启动失败
**原因**: 依赖未安装或端口被占用
**解决**:
```bash
# 重新安装依赖
rm -rf node_modules package-lock.json
npm install

# 检查端口占用
netstat -ano | findstr :4103
```

### Q2: 无法连接后端
**原因**: 后端服务未启动或端口错误
**解决**:
1. 检查后端服务是否启动
2. 访问 http://localhost:4101/swagger-ui/index.html 验证
3. 检查防火墙设置

### Q3: 批量质控没有数据
**原因**: 选择的时间范围内没有病案数据
**解决**: 使用2020年或2023年的数据进行测试

### Q4: 页面显示异常
**原因**: 浏览器缓存或兼容性问题
**解决**:
1. 清除浏览器缓存
2. 使用Chrome或Edge浏览器
3. 按F12查看控制台错误

## 性能优化

### 前端优化
- 使用生产构建: `npm run build`
- 启用Gzip压缩
- 使用CDN加载Element Plus

### 后端优化
- 数据库索引优化
- 批量查询优化
- 缓存规则数据

## 安全建议

1. 生产环境修改默认端口
2. 配置HTTPS
3. 添加用户认证
4. 限制API访问频率
5. 数据库连接使用加密

## 监控和日志

### 前端日志
- 浏览器控制台查看
- 使用Vue DevTools调试

### 后端日志
- 查看Spring Boot日志
- 配置日志级别
- 使用日志分析工具

## 备份和恢复

### 数据库备份
```bash
mysqldump -u username -p medical_qc > backup.sql
```

### 数据库恢复
```bash
mysql -u username -p medical_qc < backup.sql
```

## 升级指南

### 前端升级
```bash
# 更新依赖
npm update

# 重新构建
npm run build
```

### 后端升级
```bash
# 重新编译
mvn clean package

# 重启服务
java -jar qc-system-1.0.0.jar
```

## 技术支持

- 前端技术栈: Vue 3 + Element Plus + Axios + Vite
- 后端技术栈: Spring Boot + MySQL + MyBatis
- API文档: http://localhost:4101/swagger-ui/index.html
- 测试指南: TEST_GUIDE.md

## 版本信息

- 前端版本: 1.0.0
- 后端版本: 1.0.0
- 发布日期: 2026-01-16

---

**部署完成后，请访问 http://localhost:4103 开始使用系统！**
