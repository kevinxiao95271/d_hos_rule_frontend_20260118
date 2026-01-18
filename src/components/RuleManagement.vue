<template>
  <div class="rule-management">
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span style="font-weight: bold; font-size: 16px;">规则列表</span>
        </div>
      </template>
      
      <el-form :inline="true" style="margin-bottom: 20px;">
        <el-form-item label="规则状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 120px;">
            <el-option label="全部" value="" />
            <el-option label="已完善" value="active" />
            <el-option label="未完善" value="draft" />
          </el-select>
        </el-form-item>
        <el-form-item label="完整性">
          <el-select v-model="searchForm.completeness" placeholder="全部" clearable style="width: 120px;">
            <el-option label="全部" value="" />
            <el-option label="完整" value="complete" />
            <el-option label="部分" value="partial" />
            <el-option label="不完整" value="incomplete" />
          </el-select>
        </el-form-item>
        <el-form-item label="字段编码">
          <el-input v-model="searchForm.fieldCode" placeholder="如: A18x01" clearable style="width: 130px;" />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="搜索规则描述" clearable style="width: 150px;" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :icon="Search">搜索</el-button>
          <el-button @click="handleReset" :icon="Refresh">重置</el-button>
          <el-button type="info" @click="handleFieldSearch" :icon="Search">字段搜索</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="filteredRules" border stripe v-loading="loading">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column label="完整性" width="80" align="center">
          <template #default="{ row }">
            <el-tooltip :content="getCompletenessText(row)" placement="top">
              <span :style="{ color: getCompletenessColor(row), fontSize: '20px', fontWeight: 'bold' }">
                {{ getCompletenessIcon(row) }}
              </span>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column prop="fieldCode" label="字段编码" width="100" />
        <el-table-column prop="fieldName" label="字段名称" width="150" show-overflow-tooltip />
        <el-table-column prop="sourceTables" label="源数据表" width="200">
          <template #default="{ row }">
            <div v-if="row.sourceTables">
              <el-tag 
                v-for="table in (row.sourceTables || '').split(',')" 
                :key="table" 
                size="small" 
                type="info"
                style="margin: 2px;"
              >
                {{ table.trim() }}
              </el-tag>
            </div>
            <el-text v-else type="info" size="small">-</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="dictTypes" label="值域数据集" width="200">
          <template #default="{ row }">
            <div v-if="row.dictTypes">
              <el-tag 
                v-for="dict in (row.dictTypes || '').split(',')" 
                :key="dict" 
                size="small" 
                type="success"
                style="margin: 2px; cursor: pointer;"
                @click="handleViewDict(dict.trim())"
              >
                {{ dict.trim() }}
                <el-icon style="margin-left: 3px;"><View /></el-icon>
              </el-tag>
            </div>
            <el-text v-else type="info" size="small">-</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="ruleType" label="规则类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getRuleTypeTag(row.ruleType)" size="small">{{ getRuleTypeName(row.ruleType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="deductScore" label="扣分" width="80">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.deductScore }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="规则说明" min-width="250" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'warning'" size="small">
              {{ row.status === 'active' ? '已完善' : '未完善' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)" :icon="Edit">
              编辑
            </el-button>
            <el-button type="info" size="small" @click="handleTest(row)" :icon="VideoPlay">
              试运行
            </el-button>
            <el-button 
              v-if="row.status === 'draft'" 
              type="success" 
              size="small" 
              @click="handleActivate(row)"
              :icon="Check"
            >
              完善
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div style="margin-top: 20px; display: flex; justify-content: space-between; align-items: center;">
        <div>
          <el-tag type="success" style="margin-right: 10px;">已完善: {{ activeCount }}</el-tag>
          <el-tag type="warning" style="margin-right: 10px;">未完善: {{ draftCount }}</el-tag>
          <el-tag type="success" style="margin-right: 10px;">✓ 完整: {{ completeCount }}</el-tag>
          <el-tag type="warning" style="margin-right: 10px;">◐ 部分: {{ partialCount }}</el-tag>
          <el-tag type="danger">✗ 不完整: {{ incompleteCount }}</el-tag>
        </div>
        <el-text type="info">共 {{ filteredRules.length }} / {{ rules.length }} 条规则</el-text>
      </div>
    </el-card>

    <!-- 编辑规则对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑规则" width="60%" :close-on-click-modal="false">
      <el-form :model="editForm" label-width="120px" v-if="editForm">
        <el-form-item label="规则编码">
          <el-input v-model="editForm.ruleCode" disabled />
        </el-form-item>
        <el-form-item label="字段编码">
          <el-input v-model="editForm.fieldCode" placeholder="如: A18x01" />
        </el-form-item>
        <el-form-item label="字段名称">
          <el-input v-model="editForm.fieldName" placeholder="如: 新生儿出生体重" />
        </el-form-item>
        <el-form-item label="表名">
          <el-input v-model="editForm.tableName" placeholder="如: d_mr" />
        </el-form-item>
        <el-form-item label="源数据表">
          <el-input v-model="editForm.sourceTables" placeholder="如: d_mr,d_mr_other_1_20" />
          <el-text type="info" size="small">多个表用逗号分隔</el-text>
        </el-form-item>
        <el-form-item label="值域数据集">
          <el-input v-model="editForm.dictTypes" placeholder="如: RC001,RC002" />
          <el-text type="info" size="small">值域代码，多个用逗号分隔。如RC013表示麻醉方式值域</el-text>
        </el-form-item>
        <el-form-item label="规则类型">
          <el-select v-model="editForm.ruleType" style="width: 100%;">
            <el-option label="值检查" value="value_check" />
            <el-option label="范围检查" value="range_check" />
            <el-option label="交叉检查" value="cross_check_null" />
          </el-select>
        </el-form-item>
        <el-form-item label="扣分">
          <el-input-number v-model="editForm.deductScore" :min="-100" :max="0" :step="1" />
        </el-form-item>
        <el-form-item label="规则说明">
          <el-input v-model="editForm.description" type="textarea" :rows="4" placeholder="输入规则说明" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="editForm.status">
            <el-radio value="active">已完善</el-radio>
            <el-radio value="draft">未完善</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 规则试运行对话框 -->
    <el-dialog v-model="testDialogVisible" title="规则试运行" width="70%" :close-on-click-modal="false">
      <el-alert 
        title="试运行说明" 
        type="info" 
        :closable="false"
        style="margin-bottom: 20px;"
      >
        试运行不会保存结果到数据库，可以安全地测试规则效果。可以选择测试单个病案或批量数据。
      </el-alert>
      
      <el-form :model="testForm" label-width="120px">
        <el-divider content-position="left">测试单个病案</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="病案号 A48">
              <el-input v-model="testForm.a48" placeholder="如: 19079841" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="住院次数 A49">
              <el-input v-model="testForm.a49" placeholder="如: 1" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-divider content-position="left">或测试批量数据</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="年份">
              <el-date-picker 
                v-model="testForm.year" 
                type="year" 
                placeholder="选择年份"
                value-format="YYYY"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="月份">
              <el-select v-model="testForm.month" placeholder="可选" clearable style="width: 100%;">
                <el-option v-for="m in 12" :key="m" :label="`${m}月`" :value="m.toString()" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="返回数量限制">
          <el-input-number v-model="testForm.limit" :min="1" :max="100" :step="10" />
          <el-text type="info" style="margin-left: 10px;">限制返回的违规明细数量</el-text>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="handleRunTest" :loading="testing" :icon="VideoPlay">
            开始试运行
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-divider v-if="testResult" content-position="left">试运行结果</el-divider>
      
      <div v-if="testResult">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="规则编码">{{ testResult.ruleCode }}</el-descriptions-item>
          <el-descriptions-item label="规则说明" :span="2">{{ testResult.description }}</el-descriptions-item>
          <el-descriptions-item label="测试记录数">
            <el-tag type="primary">{{ testResult.totalRecords }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="违规数量">
            <el-tag type="danger">{{ testResult.violationCount }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="违规率" :span="2">
            <el-progress 
              :percentage="testResult.violationRate" 
              :color="testResult.violationRate > 50 ? '#F56C6C' : testResult.violationRate > 20 ? '#E6A23C' : '#67C23A'"
            />
          </el-descriptions-item>
        </el-descriptions>
        
        <el-table 
          v-if="testResult.violations && testResult.violations.length > 0" 
          :data="testResult.violations" 
          border 
          stripe
          max-height="400"
        >
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="mrKey" label="病案标识" width="150" />
          <el-table-column prop="fieldCode" label="字段编码" width="100" />
          <el-table-column prop="actualValue" label="实际值" width="120">
            <template #default="{ row }">
              <el-text type="danger">{{ row.actualValue || '空' }}</el-text>
            </template>
          </el-table-column>
          <el-table-column prop="expectedValue" label="预期值" width="150" />
          <el-table-column prop="reason" label="违规原因" min-width="250" show-overflow-tooltip />
        </el-table>
        
        <el-empty v-else description="无违规记录，规则测试通过！" />
      </div>
      
      <template #footer>
        <el-button @click="testDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 字段搜索对话框 -->
    <el-dialog v-model="fieldSearchDialogVisible" title="字段搜索" width="60%" :close-on-click-modal="false">
      <el-alert 
        title="字段搜索说明" 
        type="info" 
        :closable="false"
        style="margin-bottom: 20px;"
      >
        搜索字段在哪些表中存在（d_mr, d_mr_other_1_20, d_mr_other_21_40, d_mr_other_f）
      </el-alert>
      
      <el-form :model="fieldSearchForm" label-width="100px">
        <el-form-item label="字段名称">
          <el-input v-model="fieldSearchForm.fieldName" placeholder="如: A48, A18x01" style="width: 300px;" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRunFieldSearch" :loading="searching" :icon="Search">
            搜索
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-divider v-if="fieldSearchResult" content-position="left">搜索结果</el-divider>
      
      <div v-if="fieldSearchResult">
        <el-descriptions :column="1" border style="margin-bottom: 20px;">
          <el-descriptions-item label="字段名称">{{ fieldSearchResult.fieldName }}</el-descriptions-item>
          <el-descriptions-item label="找到表数量">
            <el-tag type="primary">{{ fieldSearchResult.foundInTables?.length || 0 }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        
        <el-table 
          v-if="fieldSearchResult.foundInTables && fieldSearchResult.foundInTables.length > 0" 
          :data="fieldSearchResult.foundInTables" 
          border 
          stripe
        >
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="tableName" label="表名" width="200" />
          <el-table-column prop="columnName" label="列名" width="150" />
          <el-table-column prop="dataType" label="数据类型" width="120" />
          <el-table-column prop="isNullable" label="可为空" width="100">
            <template #default="{ row }">
              <el-tag :type="row.isNullable ? 'warning' : 'success'" size="small">
                {{ row.isNullable ? '是' : '否' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
        
        <el-empty v-else description="未找到该字段" />
      </div>
      
      <template #footer>
        <el-button @click="fieldSearchDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 值域数据查看对话框 -->
    <el-dialog v-model="dictViewDialogVisible" title="值域数据查看" width="60%" :close-on-click-modal="false">
      <div v-if="dictViewData" v-loading="dictLoading">
        <el-descriptions :column="1" border style="margin-bottom: 20px;">
          <el-descriptions-item label="值域代码">{{ dictViewData.dictTypeCode }}</el-descriptions-item>
          <el-descriptions-item label="数据条数">
            <el-tag type="primary">{{ dictViewData.items?.length || 0 }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        
        <el-table 
          v-if="dictViewData.items && dictViewData.items.length > 0" 
          :data="dictViewData.items" 
          border 
          stripe
          max-height="400"
        >
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="dictCode" label="代码" width="120" />
          <el-table-column prop="dictName" label="名称" min-width="200" />
          <el-table-column prop="dictTypeName" label="类型名称" width="150" show-overflow-tooltip />
        </el-table>
        
        <el-empty v-else description="无值域数据" />
      </div>
      
      <template #footer>
        <el-button @click="dictViewDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Edit, Check, VideoPlay, View } from '@element-plus/icons-vue'
import api from '../api'

const rules = ref([])
const loading = ref(false)
const saving = ref(false)
const testing = ref(false)
const searching = ref(false)
const editDialogVisible = ref(false)
const testDialogVisible = ref(false)
const fieldSearchDialogVisible = ref(false)
const dictViewDialogVisible = ref(false)
const editForm = ref(null)
const testForm = ref({
  ruleId: null,
  a48: '',
  a49: '',
  year: '',
  month: '',
  limit: 10
})
const testResult = ref(null)
const fieldSearchForm = ref({
  fieldName: ''
})
const fieldSearchResult = ref(null)
const dictViewData = ref(null)
const dictLoading = ref(false)

const searchForm = ref({
  status: '',
  fieldCode: '',
  keyword: '',
  completeness: ''  // 新增：完整性筛选
})

const activeCount = computed(() => rules.value.filter(r => r.status === 'active').length)
const draftCount = computed(() => rules.value.filter(r => r.status === 'draft').length)

// 计算规则完整性
const getRuleCompleteness = (rule) => {
  const hasSourceTables = rule.sourceTables && rule.sourceTables.trim() !== ''
  const hasDictTypes = rule.dictTypes && rule.dictTypes.trim() !== ''
  
  if (hasSourceTables && hasDictTypes) return 'complete'  // 完整
  if (hasDictTypes) return 'partial'  // 部分
  return 'incomplete'  // 不完整
}

const getCompletenessIcon = (rule) => {
  const completeness = getRuleCompleteness(rule)
  if (completeness === 'complete') return '✓'
  if (completeness === 'partial') return '◐'
  return '✗'
}

const getCompletenessColor = (rule) => {
  const completeness = getRuleCompleteness(rule)
  if (completeness === 'complete') return '#67C23A'  // 绿色
  if (completeness === 'partial') return '#E6A23C'   // 橙色
  return '#F56C6C'  // 红色
}

const getCompletenessText = (rule) => {
  const completeness = getRuleCompleteness(rule)
  if (completeness === 'complete') return '完整：有源数据表和值域数据集'
  if (completeness === 'partial') return '部分：仅有值域数据集'
  return '不完整：缺少源数据表和值域数据集'
}

const completeCount = computed(() => rules.value.filter(r => getRuleCompleteness(r) === 'complete').length)
const partialCount = computed(() => rules.value.filter(r => getRuleCompleteness(r) === 'partial').length)
const incompleteCount = computed(() => rules.value.filter(r => getRuleCompleteness(r) === 'incomplete').length)

// 计算过滤后的规则列表
const filteredRules = computed(() => {
  let filtered = rules.value
  
  // 按完整性筛选
  if (searchForm.value.completeness) {
    filtered = filtered.filter(rule => {
      const completeness = getRuleCompleteness(rule)
      return completeness === searchForm.value.completeness
    })
  }
  
  return filtered
})

// 解析涉及表
const parseInvolvedTables = (tablesStr) => {
  if (!tablesStr) return []
  return tablesStr.split(',').map(t => t.trim()).filter(t => t)
}

// 解析涉及字段
const parseInvolvedFields = (fieldsStr) => {
  if (!fieldsStr) return []
  return fieldsStr.split(',').map(f => f.trim()).filter(f => f)
}

// 判断是否为值域代码（RC开头）
const isValueDomain = (field) => {
  return field && field.toUpperCase().startsWith('RC')
}

const getRuleTypeName = (type) => {
  const map = {
    'value_check': '值检查',
    'range_check': '范围检查',
    'cross_check_null': '交叉检查'
  }
  return map[type] || type
}

const getRuleTypeTag = (type) => {
  const map = {
    'value_check': 'warning',
    'range_check': 'success',
    'cross_check_null': 'danger'
  }
  return map[type] || ''
}

const loadRules = async () => {
  loading.value = true
  try {
    let res
    if (searchForm.value.status) {
      // 按状态获取规则
      res = await api.getRulesByStatus(searchForm.value.status)
    } else {
      // 获取所有规则
      res = await api.getRules()
    }
    
    if (res.code === 200) {
      rules.value = res.data || []
    } else {
      ElMessage.error(res.message || '加载规则失败')
    }
  } catch (error) {
    ElMessage.error('加载规则失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const handleSearch = async () => {
  if (!searchForm.value.fieldCode && !searchForm.value.keyword) {
    loadRules()
    return
  }
  
  loading.value = true
  try {
    const params = {}
    if (searchForm.value.fieldCode) params.fieldCode = searchForm.value.fieldCode
    if (searchForm.value.keyword) params.keyword = searchForm.value.keyword
    
    const res = await api.searchRules(params)
    if (res.code === 200) {
      rules.value = res.data || []
      ElMessage.success(`找到 ${rules.value.length} 条规则`)
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
  } catch (error) {
    ElMessage.error('搜索失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  searchForm.value = { status: '', fieldCode: '', keyword: '', completeness: '' }
  loadRules()
}

const handleEdit = (row) => {
  editForm.value = { ...row }
  editDialogVisible.value = true
}

const handleSave = async () => {
  if (!editForm.value) return
  
  saving.value = true
  try {
    const res = await api.updateRule(editForm.value)
    if (res.code === 200) {
      ElMessage.success('保存成功')
      editDialogVisible.value = false
      loadRules()
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (error) {
    ElMessage.error('保存失败: ' + error.message)
  } finally {
    saving.value = false
  }
}

const handleActivate = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认将规则"${row.fieldName}"标记为已完善状态吗？`,
      '确认操作',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await api.updateRuleStatus(row.id, 'active')
    if (res.code === 200) {
      ElMessage.success('规则已标记为已完善')
      loadRules()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败: ' + error.message)
    }
  }
}

const handleTest = (row) => {
  testForm.value = {
    ruleId: row.id,
    a48: '',
    a49: '',
    year: new Date().getFullYear().toString(),
    month: '1',
    limit: 10
  }
  testResult.value = null
  testDialogVisible.value = true
}

const handleRunTest = async () => {
  if (!testForm.value.ruleId) return
  
  // 验证输入
  const hasCase = testForm.value.a48 && testForm.value.a49
  const hasBatch = testForm.value.year
  
  if (!hasCase && !hasBatch) {
    ElMessage.warning('请输入病案号或选择年份月份')
    return
  }
  
  testing.value = true
  testResult.value = null
  
  try {
    const data = {
      ruleId: testForm.value.ruleId,
      limit: testForm.value.limit || 10
    }
    
    if (hasCase) {
      data.a48 = testForm.value.a48
      data.a49 = testForm.value.a49
    } else {
      data.year = parseInt(testForm.value.year)
      if (testForm.value.month) {
        data.month = parseInt(testForm.value.month)
      }
    }
    
    const res = await api.testRule(data)
    if (res.code === 200) {
      testResult.value = res.data
      ElMessage.success('试运行完成')
    } else {
      ElMessage.error(res.message || '试运行失败')
    }
  } catch (error) {
    ElMessage.error('试运行失败: ' + error.message)
  } finally {
    testing.value = false
  }
}

const handleFieldSearch = () => {
  fieldSearchForm.value = { fieldName: '' }
  fieldSearchResult.value = null
  fieldSearchDialogVisible.value = true
}

const handleRunFieldSearch = async () => {
  if (!fieldSearchForm.value.fieldName) {
    ElMessage.warning('请输入字段名称')
    return
  }
  
  searching.value = true
  fieldSearchResult.value = null
  
  try {
    const res = await api.searchField(fieldSearchForm.value.fieldName)
    if (res.code === 200) {
      fieldSearchResult.value = res.data
      if (res.data.foundInTables && res.data.foundInTables.length > 0) {
        ElMessage.success(`找到 ${res.data.foundInTables.length} 个表`)
      } else {
        ElMessage.info('未找到该字段')
      }
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
  } catch (error) {
    ElMessage.error('搜索失败: ' + error.message)
  } finally {
    searching.value = false
  }
}

const handleViewDict = async (dictTypeCode) => {
  if (!dictTypeCode || dictTypeCode === '-') return
  
  dictLoading.value = true
  dictViewData.value = null
  dictViewDialogVisible.value = true
  
  try {
    const res = await api.getDictByType(dictTypeCode)
    if (res.code === 200) {
      dictViewData.value = {
        dictTypeCode: dictTypeCode,
        items: res.data || []
      }
      ElMessage.success(`加载了 ${res.data?.length || 0} 条值域数据`)
    } else {
      ElMessage.error(res.message || '加载失败')
    }
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    dictLoading.value = false
  }
}

onMounted(() => {
  loadRules()
})
</script>

<style scoped>
.rule-management {
  height: 100%;
}
</style>
