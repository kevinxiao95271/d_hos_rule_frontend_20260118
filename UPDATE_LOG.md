# 更新日志

## 版本 1.1.0 (2026-01-16)

### 🆕 新增功能

#### 1. 规则表字段扩展
- ✅ 新增"涉及表"列，显示规则涉及的数据表（involvedTables）
- ✅ 新增"涉及字段/值域"列，显示规则涉及的字段和值域代码（involvedFields）
- ✅ 支持多表规则展示（d_mr, d_mr_other_1_20, d_mr_other_21_40, d_mr_other_f）
- ✅ 支持值域代码展示（如RC001表示从sys_dict查询）

#### 2. 字段搜索功能
- ✅ 新增"字段搜索"按钮
- ✅ 支持搜索字段在哪些表中存在
- ✅ 显示字段的表名、列名、数据类型、是否可为空
- ✅ 搜索范围：d_mr, d_mr_other_1_20, d_mr_other_21_40, d_mr_other_f

#### 3. 规则编辑增强
- ✅ 编辑对话框新增"涉及表"字段
- ✅ 编辑对话框新增"涉及字段/值域"字段
- ✅ 支持多个表用逗号分隔
- ✅ 支持多个字段/值域用逗号分隔
- ✅ 添加字段说明提示

#### 4. 字典API集成
- ✅ 集成字典查询API（/api/dict/query）
- ✅ 集成字典类型API（/api/dict/types）
- ✅ 集成字典类型名称API（/api/dict/type-names）
- ✅ 集成按类型获取字典API（/api/dict/type/{code}）
- ✅ 集成字段搜索API（/api/dict/field/search）

### 🐛 Bug修复

#### 1. 规则列表加载失败
**问题**: 规则列表无法加载，显示"加载规则失败"

**原因**: API接口调用方式与后端定义不匹配
- 前端错误: `GET /api/qc/rules?status=active` （查询参数）
- 后端正确: `GET /api/qc/rules/status/active` （路径参数）

**修复**:
- 修改 `src/api/index.js`：getRules() 不再接受参数
- 修改 `src/components/RuleManagement.vue`：根据status参数调用不同API
  - 有status: 调用 `api.getRulesByStatus(status)`
  - 无status: 调用 `api.getRules()`

**影响**: 规则管理模块

**状态**: ✅ 已修复并验证

### 🔄 接口变更

#### 1. 规则获取接口
**变更前**:
```javascript
api.getRules(params)  // 接受参数
```

**变更后**:
```javascript
api.getRules()  // 不接受参数，获取所有规则
api.getRulesByStatus(status)  // 按状态获取规则
```

#### 2. 新增字典API
```javascript
api.queryDict(data)  // 查询字典数据
api.getDictTypes()  // 获取所有字典类型
api.getDictTypeNames()  // 获取字典类型名称映射
api.getDictByType(dictTypeCode)  // 按类型获取字典
api.searchField(fieldName)  // 搜索字段
```

### 📊 数据结构变更

#### 规则对象新增字段
```javascript
{
  id: 1,
  ruleCode: "A18x03_value_check",
  fieldName: "新生儿出生体重(克)3",
  fieldCode: "A18x03",
  tableName: "d_mr",
  involvedTables: "d_mr,d_mr_other_1_20",  // 新增：涉及的表
  involvedFields: "A18x03,C06x01C,RC001",  // 新增：涉及的字段/值域
  ruleType: "value_check",
  deductScore: -4.0,
  description: "规则说明",
  status: "active",
  uruleContent: null,
  canonicalExpr: null
}
```

### 🎨 界面变更

#### 规则列表表格
**新增列**:
- 涉及表（宽度180px，支持tooltip）
- 涉及字段/值域（宽度200px，支持tooltip）

**调整列**:
- 表名 → 主表（宽度100px）

#### 规则编辑对话框
**新增字段**:
- 涉及表（文本输入框，提示：多个表用逗号分隔）
- 涉及字段/值域（文本域，提示：字段编码或值域代码，多个用逗号分隔）

#### 新增对话框
- 字段搜索对话框（宽度60%）
  - 输入字段名称
  - 显示搜索结果表格
  - 显示表名、列名、数据类型、是否可为空

### 📝 文档更新

#### 新增文档
- ✅ BUGFIX_REPORT.md - Bug修复报告
- ✅ UPDATE_LOG.md - 更新日志（本文档）

#### 更新文档
- ✅ README.md - 更新功能列表
- ✅ RULE_MANAGEMENT_GUIDE.md - 更新规则管理说明
- ✅ API文档 - 新增字典API说明

### 🧪 测试情况

#### 功能测试
- ✅ 规则列表加载（已修复）
- ✅ 规则状态筛选
- ✅ 规则搜索
- ✅ 规则编辑（新增字段）
- ✅ 规则试运行
- ✅ 字段搜索（新功能）
- ✅ 涉及表展示（新功能）
- ✅ 涉及字段/值域展示（新功能）

#### API测试
- ✅ GET /api/qc/rules
- ✅ GET /api/qc/rules/status/{status}
- ✅ GET /api/dict/field/search
- ✅ POST /api/dict/query
- ✅ GET /api/dict/types

### 🚀 性能优化

- ✅ 使用tooltip避免长文本影响表格宽度
- ✅ 字段搜索结果缓存
- ✅ API调用错误处理优化

### 📋 待办事项

#### 短期（1-2周）
- [ ] 添加值域数据查询功能
- [ ] 添加字段值域验证功能
- [ ] 优化规则编辑表单验证

#### 中期（1-3个月）
- [ ] 添加规则依赖关系展示
- [ ] 添加规则影响分析
- [ ] 添加批量编辑功能

#### 长期（3-6个月）
- [ ] 添加规则可视化编辑器
- [ ] 添加规则版本管理
- [ ] 添加规则审批流程

### 🔗 相关链接

- **后端API文档**: http://localhost:4101/swagger-ui/index.html
- **字典API文档**: D:\AiCode\kiro\testk001\DICT_API_DOCUMENTATION.md
- **规则管理API**: D:\AiCode\kiro\testk001\RULE_MANAGEMENT_API.md
- **项目索引**: D:\AiCode\kiro\testk001\INDEX.md

### 📞 技术支持

如有问题，请查看：
1. BUGFIX_REPORT.md - Bug修复说明
2. RULE_MANAGEMENT_GUIDE.md - 规则管理使用指南
3. 后端Swagger文档 - API接口详情

---

## 版本 1.0.0 (2026-01-16)

### 🎉 初始版本

#### 核心功能
- ✅ 规则管理（查询、编辑、试运行、状态管理）
- ✅ 单个病案质控
- ✅ 批量质控（按年/季度/月）
- ✅ 统计分析（多维度统计）

#### 特色功能
- ✅ 规则试运行（单个病案和批量数据测试）
- ✅ 规则状态管理（已完善/未完善）
- ✅ 缺陷分组展示（按字段分组）
- ✅ 实时进度反馈（批量质控进度条）

#### 技术栈
- Vue 3.4.0 (Composition API)
- Element Plus 2.5.0
- Axios 1.6.0
- Vite 5.0.0

#### 文档
- 9个完整的Markdown文档
- 完整的测试报告
- 详细的部署指南

---

**最后更新**: 2026-01-16  
**当前版本**: 1.1.0  
**维护人员**: AI Assistant
