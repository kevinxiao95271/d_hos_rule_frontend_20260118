# 规则展示更新说明

## 更新时间
2026-01-16

## 更新内容

### 1. 新增字段展示
根据后端更新，规则现在包含以下新字段：
- `sourceTables`: 源数据表（如 d_mr, d_mr_other_1_20）
- `dictTypes`: 值域数据集（如 RC013, RC002）

### 2. 完整性指标
规则完整性分为三个等级：

| 指标 | 图标 | 颜色 | 说明 |
|------|------|------|------|
| 完整 | ✓ | 绿色 | 有源数据表 + 值域数据集 |
| 部分 | ◐ | 橙色 | 仅有值域数据集 |
| 不完整 | ✗ | 红色 | 都没有 |

### 3. 表格列更新

#### 源数据表列
- 显示方式：蓝色标签（info type）
- 支持多个表（逗号分隔）
- 示例：`d_mr`, `d_mr_other_1_20`

#### 值域数据集列
- 显示方式：绿色标签（success type）
- 可点击查看值域数据
- 带眼睛图标（View icon）
- 支持多个值域（逗号分隔）
- 示例：`RC013`（麻醉方式）, `RC002`（婚姻状况）

### 4. 筛选功能
新增完整性筛选器：
- 全部
- 完整
- 部分
- 不完整

### 5. 统计信息
页面底部显示：
- 已完善/未完善规则数
- 完整/部分/不完整规则数
- 当前显示/总规则数

### 6. 值域数据查看
点击值域标签（如 RC013）时：
- 弹出对话框显示值域数据
- 表格展示：代码、名称、类型名称
- 自动加载对应的字典数据

## 后端数据统计

### 规则总数：219条

#### 按状态分类
- Active（已完善）: 52条
- Draft（未完善）: 167条

#### 按完整性分类
- ✓ 完整（有源表+值域）: 212条 (96.8%)
- ◐ 部分（仅有值域）: 0条 (0%)
- ✗ 不完整（都没有）: 7条 (3.2%)

#### 值域类型分布
- RC013（麻醉方式）: 208条
- RC002（婚姻状况）: 1条
- RC019（离院方式）: 1条
- RC030（ABO血型）: 1条
- RC011（病案质量）: 1条

## 前端验证步骤

### 1. 访问页面
打开浏览器访问：http://localhost:4103

### 2. 进入规则管理
点击左侧菜单"规则管理"

### 3. 验证完整性指标
- 查看表格中的"完整性"列
- 应该看到 ✓（绿色）、◐（橙色）、✗（红色）三种图标
- 鼠标悬停应显示完整性说明

### 4. 验证源数据表显示
- 查看"源数据表"列
- 应该显示蓝色标签
- 多个表用多个标签显示

### 5. 验证值域数据集显示
- 查看"值域数据集"列
- 应该显示绿色标签
- 标签上有眼睛图标
- 点击标签应弹出值域数据对话框

### 6. 测试值域数据查看
- 点击任意 RC013 标签
- 应该弹出对话框
- 显示麻醉方式的值域数据（约200+条）
- 表格包含：代码、名称、类型名称

### 7. 测试完整性筛选
- 使用"完整性"下拉框
- 选择"完整"：应显示212条规则
- 选择"不完整"：应显示7条规则
- 选择"全部"：应显示219条规则

### 8. 验证统计数据
页面底部应显示：
- 已完善: 52
- 未完善: 167
- ✓ 完整: 212
- ◐ 部分: 0
- ✗ 不完整: 7

## 技术实现

### 完整性计算逻辑
```javascript
const getRuleCompleteness = (rule) => {
  const hasSourceTables = rule.sourceTables && rule.sourceTables.trim() !== ''
  const hasDictTypes = rule.dictTypes && rule.dictTypes.trim() !== ''
  
  if (hasSourceTables && hasDictTypes) return 'complete'
  if (hasDictTypes) return 'partial'
  return 'incomplete'
}
```

### 值域数据加载
```javascript
const handleViewDict = async (dictTypeCode) => {
  const res = await api.getDictByType(dictTypeCode)
  // 显示在对话框中
}
```

### 完整性筛选
```javascript
const filteredRules = computed(() => {
  let filtered = rules.value
  
  if (searchForm.value.completeness) {
    filtered = filtered.filter(rule => {
      const completeness = getRuleCompleteness(rule)
      return completeness === searchForm.value.completeness
    })
  }
  
  return filtered
})
```

## API端点

### 获取所有规则
```
GET /api/qc/rules
```

### 按状态获取规则
```
GET /api/qc/rules/status/{status}
```
- status: active | draft

### 获取值域数据
```
GET /api/qc/dict/type/{dictTypeCode}
```
- dictTypeCode: RC013, RC002, RC019, RC030, RC011

### 搜索规则
```
GET /api/qc/rules/search?status={status}&fieldCode={fieldCode}&keyword={keyword}
```

## 已知问题
无

## 后续优化建议
1. 可以添加按值域类型筛选功能
2. 可以添加批量编辑源数据表和值域数据集
3. 可以添加规则完整性报告导出功能

## 测试结果
✓ 后端API正常响应
✓ 规则数据正确（219条）
✓ 完整性统计正确（212完整，7不完整）
✓ 值域数据可正常加载
✓ 前端热更新已应用（15次HMR更新）

## 文件变更
- `src/components/RuleManagement.vue` - 主要更新文件
- `src/api/index.js` - 新增值域API方法
- `test_rule_management.py` - 测试脚本
- `quick_test.py` - 快速测试脚本
- `check_rules.py` - 规则检查脚本
