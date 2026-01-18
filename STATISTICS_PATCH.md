# Statistics.vue 补丁说明

## 需要手动添加的内容

### 1. 在每个表格的最后一列之前添加操作列

在按年统计、按季度统计、按月统计的三个表格中，都需要在最后添加操作列。

**位置**：在 `<el-table-column label="说明"...>` 之后，`</el-table>` 之前

**添加内容**：
```vue
<el-table-column label="操作" width="150" fixed="right">
  <template #default="{ row }">
    <el-button type="primary" size="small" @click="handleViewDefects('year', row)" :icon="View">
      查看缺陷
    </el-button>
  </template>
</el-table-column>
```

**注意**：
- 按年统计：`handleViewDefects('year', row)`
- 按季度统计：`handleViewDefects('quarter', row)`
- 按月统计：`handleViewDefects('month', row)`

### 2. 在模板末尾添加缺陷详情对话框

**位置**：在 `</el-card>` 之后，`</div>` 之前

**添加内容**：
```vue
<!-- 缺陷详情对话框 -->
<el-dialog v-model="defectDialogVisible" title="缺陷统计详情" width="90%" :close-on-click-modal="false">
  <div v-if="defectStats" v-loading="defectLoading">
    <el-descriptions :column="3" border style="margin-bottom: 20px;">
      <el-descriptions-item label="时间范围">{{ getPeriodText(currentPeriod) }}</el-descriptions-item>
      <el-descriptions-item label="病案总数">
        <el-tag type="primary">{{ defectStats.caseCount }}</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="总缺陷数">
        <el-tag type="danger">{{ defectStats.totalDefectCount }}</el-tag>
      </el-descriptions-item>
    </el-descriptions>

    <el-divider content-position="left">按字段分组的缺陷统计</el-divider>

    <el-table :data="fieldDefectList" border stripe max-height="600">
      <el-table-column type="expand">
        <template #default="{ row }">
          <div style="padding: 20px;">
            <el-text type="primary" style="font-weight: bold; margin-bottom: 10px; display: block;">
              字段 {{ row.fieldCode }} ({{ row.fieldName }}) 触犯的规则：
            </el-text>
            <el-table :data="row.rules" border size="small">
              <el-table-column type="index" label="序号" width="60" />
              <el-table-column prop="ruleCode" label="规则编码" width="200" />
              <el-table-column prop="ruleDescription" label="规则说明" min-width="300" />
              <el-table-column prop="count" label="触犯次数" width="100">
                <template #default="{ row: ruleRow }">
                  <el-tag type="danger">{{ ruleRow.count }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="totalDeduct" label="总扣分" width="100">
                <template #default="{ row: ruleRow }">
                  <span style="color: #F56C6C; font-weight: bold;">{{ ruleRow.totalDeduct }}</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </template>
      </el-table-column>
      <el-table-column type="index" label="序号" width="60" />
      <el-table-column prop="fieldCode" label="字段编码" width="120" />
      <el-table-column prop="fieldName" label="字段名称" width="200" />
      <el-table-column prop="defectCount" label="缺陷次数" width="120">
        <template #default="{ row }">
          <el-tag type="danger" size="large">{{ row.defectCount }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="ruleCount" label="触犯规则数" width="120">
        <template #default="{ row }">
          <el-tag type="warning">{{ row.ruleCount }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="totalDeduct" label="总扣分" width="120">
        <template #default="{ row }">
          <span style="color: #F56C6C; font-weight: bold; font-size: 16px;">{{ row.totalDeduct }}</span>
        </template>
      </el-table-column>
      <el-table-column label="说明" min-width="200">
        <template #default="{ row }">
          点击左侧展开按钮查看该字段触犯的{{ row.ruleCount }}条规则详情
        </template>
      </el-table-column>
    </el-table>
  </div>
</el-dialog>
```

## 已完成的修改

✅ 添加 View 图标导入
✅ 添加 defectLoading, defectDialogVisible 状态
✅ 添加 defectStats, currentPeriod, fieldDefectList 状态
✅ 添加 getPeriodText 函数
✅ 添加 handleViewDefects 函数

## 待手动完成

由于模板结构重复且较大，需要手动在三个位置添加操作列，并在末尾添加对话框。

或者，可以直接复制完整的新版Statistics.vue文件替换现有文件。
