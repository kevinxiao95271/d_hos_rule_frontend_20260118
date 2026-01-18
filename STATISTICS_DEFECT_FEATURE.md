# 统计分析 - 按字段展示缺陷功能

## 功能说明

在统计分析页面中，为每个统计记录添加"查看缺陷"按钮，点击后可以：
1. 按字段分组展示缺陷统计
2. 展开查看每个字段触犯了哪些规则
3. 显示每条规则的触犯次数和扣分情况

## 数据来源

根据API文档，批量明细接口返回的数据结构：
```json
{
  "code": 200,
  "data": [
    {
      "mrKey": "20004836_1",
      "defectCount": 2,
      "defectsByField": {
        "A18x01": [
          {
            "fieldCode": "A18x01",
            "fieldName": "新生儿出生体重",
            "ruleCode": "A18x01_range_check",
            "ruleDescription": "新生儿出生体重范围：100克-9999克",
            "actualValue": "0",
            "expectedValue": "100.0-9999.0",
            "deductScore": -4.0
          }
        ]
      }
    }
  ]
}
```

## 实现步骤

### 1. 添加"查看缺陷"按钮

在每个统计表格中添加操作列：
```vue
<el-table-column label="操作" width="150" fixed="right">
  <template #default="{ row }">
    <el-button 
      type="primary" 
      size="small" 
      @click="handleViewDefects('year', row)" 
      :icon="View"
    >
      查看缺陷
    </el-button>
  </template>
</el-table-column>
```

### 2. 获取批量明细数据

```javascript
const handleViewDefects = async (periodType, row) => {
  const data = {
    periodType: periodType,
    year: row.year,
    quarter: row.quarter,  // 如果是季度
    month: row.month       // 如果是月份
  }
  
  const res = await api.getBatchCases(data)
  // 处理返回的病案列表
}
```

### 3. 汇总按字段分组的缺陷

```javascript
const fieldMap = {}

cases.forEach(caseData => {
  if (caseData.defectsByField) {
    Object.keys(caseData.defectsByField).forEach(fieldCode => {
      const defects = caseData.defectsByField[fieldCode]
      
      if (!fieldMap[fieldCode]) {
        fieldMap[fieldCode] = {
          fieldCode: fieldCode,
          fieldName: defects[0]?.fieldName,
          defectCount: 0,
          totalDeduct: 0,
          ruleMap: {}
        }
      }
      
      defects.forEach(defect => {
        fieldMap[fieldCode].defectCount++
        fieldMap[fieldCode].totalDeduct += Math.abs(defect.deductScore)
        
        // 按规则汇总
        const ruleCode = defect.ruleCode
        if (!fieldMap[fieldCode].ruleMap[ruleCode]) {
          fieldMap[fieldCode].ruleMap[ruleCode] = {
            ruleCode: ruleCode,
            ruleDescription: defect.ruleDescription,
            count: 0,
            totalDeduct: 0
          }
        }
        
        fieldMap[fieldCode].ruleMap[ruleCode].count++
        fieldMap[fieldCode].ruleMap[ruleCode].totalDeduct += Math.abs(defect.deductScore)
      })
    })
  }
})
```

### 4. 展示缺陷统计

使用可展开的表格：
```vue
<el-table :data="fieldDefectList" border stripe>
  <el-table-column type="expand">
    <template #default="{ row }">
      <!-- 展开显示该字段触犯的规则列表 -->
      <el-table :data="row.rules" border size="small">
        <el-table-column prop="ruleCode" label="规则编码" />
        <el-table-column prop="ruleDescription" label="规则说明" />
        <el-table-column prop="count" label="触犯次数" />
        <el-table-column prop="totalDeduct" label="总扣分" />
      </el-table>
    </template>
  </el-table-column>
  <el-table-column prop="fieldCode" label="字段编码" />
  <el-table-column prop="fieldName" label="字段名称" />
  <el-table-column prop="defectCount" label="缺陷次数" />
  <el-table-column prop="ruleCount" label="触犯规则数" />
  <el-table-column prop="totalDeduct" label="总扣分" />
</el-table>
```

## 界面效果

### 统计列表
```
┌────┬────┬────────┬──────────┬──────────┬──────────┬────────┬────────┐
│年份│病案│总缺陷数│平均缺陷  │平均得分  │说明      │操作    │
├────┼────┼────────┼──────────┼──────────┼──────────┼────────┤
│2020│ 94 │  276   │  2.94    │  88.26   │...       │[查看缺陷]│
└────┴────┴────────┴──────────┴──────────┴──────────┴────────┘
```

### 缺陷详情对话框
```
┌─────────────────────────────────────────────────────────────┐
│ 缺陷统计详情                                          [×]   │
├─────────────────────────────────────────────────────────────┤
│ 时间范围: 2020年1月  │ 病案总数: 94  │ 总缺陷数: 276      │
├─────────────────────────────────────────────────────────────┤
│ 按字段分组的缺陷统计                                        │
│                                                             │
│ ▼ A18x01  新生儿出生体重  缺陷:50次  规则:2条  扣分:200    │
│   ├─ A18x01_range_check  范围检查  触犯30次  扣分120       │
│   └─ A18x01_value_check  值检查    触犯20次  扣分80        │
│                                                             │
│ ▶ C43x03C 麻醉方式        缺陷:30次  规则:1条  扣分:15     │
│                                                             │
│ ▶ A02     婚姻状况        缺陷:20次  规则:1条  扣分:10     │
└─────────────────────────────────────────────────────────────┘
```

## 修改文件

- `src/components/Statistics.vue` - 添加查看缺陷功能

## 验证步骤

1. 访问 http://localhost:4103
2. 进入统计分析页面
3. 查询2020年数据
4. 点击"查看缺陷"按钮
5. 查看按字段分组的缺陷统计
6. 点击展开按钮查看规则详情

---

**状态**: 待实现  
**优先级**: 高  
**预计工作量**: 1小时
