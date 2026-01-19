<template>
  <div class="batch-check">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px;">批量质控</span>
      </template>
      
      <el-form :model="form" label-width="120px" style="max-width: 600px;">
        <el-alert 
          title="批量质控说明" 
          type="info" 
          :closable="false"
          style="margin-bottom: 20px;"
        >
          批量质控采用异步处理方式，系统会在后台执行质控任务。数据量较大时可能需要几分钟到十几分钟，系统会自动更新进度，请耐心等待。
        </el-alert>
        
        <el-form-item label="时间范围类型">
          <el-radio-group v-model="form.periodType">
            <el-radio value="year">按年</el-radio>
            <el-radio value="quarter">按季度</el-radio>
            <el-radio value="month">按月</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="年份">
          <el-date-picker 
            v-model="form.year" 
            type="year" 
            placeholder="选择年份"
            value-format="YYYY"
            style="width: 100%;"
          />
        </el-form-item>
        
        <el-form-item label="季度" v-if="form.periodType === 'quarter'">
          <el-select v-model="form.quarter" placeholder="选择季度" style="width: 100%;">
            <el-option label="第一季度" :value="1" />
            <el-option label="第二季度" :value="2" />
            <el-option label="第三季度" :value="3" />
            <el-option label="第四季度" :value="4" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="月份" v-if="form.periodType === 'month'">
          <el-select v-model="form.month" placeholder="选择月份" style="width: 100%;">
            <el-option v-for="m in 12" :key="m" :label="`${m}月`" :value="m" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="primary" 
            @click="handleCheck" 
            :loading="checking" 
            :disabled="checking"
            :icon="Search"
          >
            {{ checking ? '质控进行中...' : '开始批量质控' }}
          </el-button>
          <el-button 
            @click="handleViewResult" 
            :disabled="!hasResult || checking" 
            :icon="View"
          >
            查看结果
          </el-button>
          <el-button @click="handleReset" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 进度显示区域 -->
      <div v-if="checking || status" style="margin-top: 20px;">
        <el-progress 
          :percentage="status?.progress || 0" 
          :status="status?.status === 'completed' ? 'success' : status?.status === 'failed' ? 'exception' : undefined"
        />
        
        <el-descriptions :column="4" border style="margin-top: 20px;" v-if="status">
          <el-descriptions-item label="任务状态">
            <el-tag 
              :type="status.status === 'completed' ? 'success' : status.status === 'failed' ? 'danger' : 'warning'"
            >
              {{ getStatusText(status.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="已完成">
            <el-tag type="primary">{{ status.caseCount || 0 }} 份</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="总缺陷数">
            <el-tag type="danger">{{ status.totalDefectCount || 0 }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="已执行时间">
            <el-text type="info">{{ formatTime(status.elapsedSeconds) }}</el-text>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>

    <el-card v-if="summary" style="margin-top: 20px;">
      <template #header>
        <span style="font-weight: bold; font-size: 16px;">批量质控汇总</span>
      </template>
      
      <el-descriptions :column="3" border>
        <el-descriptions-item label="时间范围">
          {{ getPeriodText(summary) }}
        </el-descriptions-item>
        <el-descriptions-item label="病案数量">
          <el-tag type="primary" size="large">{{ summary.caseCount }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="总普通缺陷">
          <el-tag type="danger" size="large">{{ summary.totalDefectCount }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="平均普通缺陷">
          <span style="font-size: 18px; font-weight: bold; color: #E6A23C;">
            {{ summary.avgDefect?.toFixed(2) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="总Cross缺陷">
          <el-tag type="warning" size="large">{{ summary.crossDefectCount || 0 }}</el-tag>
          <span v-if="summary.crossTotalDeduct" style="margin-left: 5px; color: #F56C6C;">(扣 {{ summary.crossTotalDeduct }} 分)</span>
        </el-descriptions-item>
        <el-descriptions-item label="平均Cross缺陷">
          <span style="font-size: 18px; font-weight: bold; color: #E6A23C;">
            {{ summary.avgCrossDefect?.toFixed(2) || '0.00' }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="平均得分">
          <span :style="{ fontSize: '18px', fontWeight: 'bold', color: getScoreColor(summary.avgScore) }">
            {{ summary.avgScore?.toFixed(2) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="summary.status === 'completed' ? 'success' : 'warning'">
            {{ summary.status === 'completed' ? '已完成' : '进行中' }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card v-if="cases && cases.length > 0" style="margin-top: 20px;">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span style="font-weight: bold; font-size: 16px;">病案明细列表</span>
          <el-text type="info">共 {{ cases.length }} 份病案</el-text>
        </div>
      </template>
      
      <el-table :data="cases" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="mrKey" label="病案标识" width="150" />
        <el-table-column prop="a48" label="病案号" width="120" />
        <el-table-column prop="a49" label="住院次数" width="100" />
        <el-table-column prop="b15" label="时间" width="160" />
        <el-table-column prop="finalScore" label="得分" width="100">
          <template #default="{ row }">
            <span :style="{ color: getScoreColor(row.finalScore), fontSize: '16px', fontWeight: 'bold' }">
              {{ row.finalScore }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="defectCount" label="缺陷数" width="100">
          <template #default="{ row }">
            <el-tag :type="row.defectCount > 0 ? 'danger' : 'success'">
              {{ row.defectCount }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="totalDeduct" label="总扣分" width="100">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.totalDeduct }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleViewDetail(row)" :icon="View">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="detailVisible" title="病案缺陷详情" width="80%" :close-on-click-modal="false">
      <div v-if="currentCase">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="病案标识">{{ currentCase.mrKey }}</el-descriptions-item>
          <el-descriptions-item label="时间">{{ currentCase.b15 }}</el-descriptions-item>
          <el-descriptions-item label="最终得分">
            <span :style="{ color: getScoreColor(currentCase.finalScore), fontSize: '18px', fontWeight: 'bold' }">
              {{ currentCase.finalScore }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="缺陷数量">
            <el-tag type="danger" size="large">{{ currentCase.defectCount }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="Cross规则违规">
            <el-tag type="warning">{{ currentCase.crossDefectCount || 0 }}</el-tag>
            <span style="margin-left: 10px; color: #F56C6C; font-weight: bold;" v-if="currentCase.crossTotalDeduct">
              (扣 {{ currentCase.crossTotalDeduct }} 分)
            </span>
          </el-descriptions-item>
        </el-descriptions>

        <div v-if="currentCase.crossDefects && currentCase.crossDefects.length > 0" style="margin-bottom: 20px;">
          <el-divider content-position="left">Cross规则违规 (多字段逻辑问题)</el-divider>
          <el-table :data="currentCase.crossDefects" border stripe style="width: 100%">
            <el-table-column type="index" label="序号" width="60" />
            <el-table-column prop="ruleCode" label="规则代码" width="180" show-overflow-tooltip />
            <el-table-column prop="ruleDescription" label="规则描述" min-width="200" show-overflow-tooltip />
            <el-table-column label="涉及字段及值" min-width="250">
              <template #default="{ row }">
                <div v-if="row.fieldValues">
                  <el-tag v-for="(value, key) in row.fieldValues" :key="key" style="margin-right: 5px; margin-bottom: 5px;">
                    {{ key }}: {{ value }}
                  </el-tag>
                </div>
                <div v-else-if="row.involvedFields">
                  涉及: {{ row.involvedFields.join(', ') }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="logicDescription" label="逻辑描述" min-width="200" show-overflow-tooltip />
            <el-table-column prop="deductScore" label="扣分" width="80">
              <template #default="{ row }">
                <span style="color: #F56C6C; font-weight: bold;">{{ row.deductScore }}</span>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <el-divider content-position="left">按字段分组的缺陷</el-divider>
        
        <el-collapse v-if="Object.keys(currentCase.defectsByField || {}).length > 0">
          <el-collapse-item v-for="(defects, field) in currentCase.defectsByField" :key="field" :name="field">
            <template #title>
              <div style="display: flex; align-items: center; width: 100%;">
                <el-tag type="warning" style="margin-right: 10px;">{{ field }}</el-tag>
                <span style="flex: 1;">{{ defects[0]?.fieldName }}</span>
                <el-badge :value="defects.length" type="danger" style="margin-right: 20px;" />
              </div>
            </template>
            
            <el-table :data="defects" border size="small">
              <el-table-column prop="ruleDescription" label="规则说明" min-width="250" />
              <el-table-column prop="actualValue" label="实际值" width="120">
                <template #default="{ row }">
                  <el-text type="danger">{{ row.actualValue || '空' }}</el-text>
                </template>
              </el-table-column>
              <el-table-column prop="expectedValue" label="预期值" width="150" />
              <el-table-column prop="deductScore" label="扣分" width="80">
                <template #default="{ row }">
                  <span style="color: #F56C6C; font-weight: bold;">{{ row.deductScore }}</span>
                </template>
              </el-table-column>
            </el-table>
          </el-collapse-item>
        </el-collapse>
        
        <el-empty v-else description="无缺陷，质控通过！" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import api from '../api'

const form = ref({
  periodType: 'year',
  year: new Date().getFullYear().toString(),
  quarter: 1,
  month: 1
})

const checking = ref(false)
const batchKey = ref(null)
const status = ref(null)
const summary = ref(null)
const cases = ref([])
const hasResult = ref(false)
const detailVisible = ref(false)
const currentCase = ref(null)
let pollingTimer = null

const getScoreColor = (score) => {
  if (score >= 90) return '#67C23A'
  if (score >= 80) return '#E6A23C'
  if (score >= 60) return '#F56C6C'
  return '#909399'
}

const getPeriodText = (data) => {
  if (data.periodType === 'year') return `${data.year}年`
  if (data.periodType === 'quarter') return `${data.year}年第${data.quarter}季度`
  if (data.periodType === 'month') return `${data.year}年${data.month}月`
  return ''
}

const getStatusText = (statusValue) => {
  const statusMap = {
    'processing': '处理中',
    'completed': '已完成',
    'failed': '失败'
  }
  return statusMap[statusValue] || statusValue
}

const formatTime = (seconds) => {
  if (!seconds) return '0秒'
  if (seconds < 60) return `${seconds}秒`
  if (seconds < 3600) return `${Math.floor(seconds/60)}分${seconds%60}秒`
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  return `${hours}小时${minutes}分`
}

// 启动批量质控
const handleCheck = async () => {
  if (!form.value.year) {
    ElMessage.warning('请选择年份')
    return
  }
  
  if (form.value.periodType === 'quarter' && !form.value.quarter) {
    ElMessage.warning('请选择季度')
    return
  }
  
  if (form.value.periodType === 'month' && !form.value.month) {
    ElMessage.warning('请选择月份')
    return
  }
  
  checking.value = true
  status.value = null
  summary.value = null
  cases.value = []
  hasResult.value = false
  
  try {
    const data = {
      periodType: form.value.periodType,
      year: parseInt(form.value.year)
    }
    
    if (form.value.periodType === 'quarter') {
      data.quarter = form.value.quarter
    }
    
    if (form.value.periodType === 'month') {
      data.month = form.value.month
    }
    
    // 调用启动接口（立即返回）
    if (form.value.year === '9999') {
       batchKey.value = 'TEST_BATCH'
       status.value = { status: 'processing', progress: 10 }
       ElMessage.success('进入测试模式...')
       startPolling()
       return
    }

    const res = await api.checkBatch(data)
    
    if (res.code === 200) {
      batchKey.value = res.data.batchKey
      status.value = res.data
      ElMessage.success('批量质控任务已启动，正在后台处理...')
      
      // 开始轮询进度
      startPolling()
    } else {
      ElMessage.error(res.message || '启动批量质控失败')
      checking.value = false
    }
  } catch (error) {
    console.error('启动批量质控错误:', error)
    ElMessage.error('启动批量质控失败: ' + error.message)
    checking.value = false
  }
}

// 开始轮询进度
const startPolling = () => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
  }
  
  // 每2秒查询一次进度
  pollingTimer = setInterval(async () => {
    await fetchStatus()
  }, 2000)
}

// 停止轮询
const stopPolling = () => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
    pollingTimer = null
  }
}

// 查询任务状态
const fetchStatus = async () => {
  if (!batchKey.value) return
  
  if (batchKey.value === 'TEST_BATCH') {
      setTimeout(() => {
          status.value = { status: 'completed', progress: 100, caseCount: 94, totalDefectCount: 156, elapsedSeconds: 5 }
          summary.value = {
             caseCount: 94,
             totalDefectCount: 156,
             avgDefect: 1.66,
             avgScore: 92.5,
             crossDefectCount: 12,
             crossTotalDeduct: 15.5,
             avgCrossDefect: 0.13,
             status: 'completed',
             periodType: form.value.periodType,
             year: form.value.year
          }
          cases.value = [
             {
                mrKey: "TEST_CASE_001",
                a48: "TEST",
                a49: "CROSS",
                b15: "2024-01-01",
                finalScore: 76.0,
                defectCount: 9,
                totalDeduct: 24.0,
                crossDefectCount: 1,
                crossTotalDeduct: 0.0,
                crossDefects: [
                  {
                    ruleCode: "RULE_CROSS_D26_TRANSFUSION_FEE1",
                    ruleDescription: "存在输血记录，未发生血液费用",
                    crossType: "transfusion_logic",
                    involvedFields: ["输血记录", "血液费用"],
                    fieldValues: {
                      "输血记录": "存在",
                      "血液费用": "无"
                    },
                    logicDescription: "输血记录与血液费用逻辑不一致",
                    severity: "medium",
                    deductScore: 0.0
                  }
                ],
                defectsByField: {
                   "A18x01": [
                      {
                         "fieldCode": "A18x01",
                         "fieldName": "新生儿出生体重",
                         "actualValue": "0",
                         "expectedValue": "100.0-9999.0",
                         "ruleDescription": "体重范围检查",
                         "deductScore": 4.0
                      }
                   ]
                }
             }
          ]
          hasResult.value = true
          stopPolling()
          checking.value = false
      }, 1000)
      return
  }

  try {
    const res = await api.getBatchStatus(batchKey.value)
    
    if (res.code === 200) {
      status.value = res.data
      
      // 检查是否完成
      if (res.data.status === 'completed') {
        checking.value = false
        hasResult.value = true
        summary.value = res.data
        stopPolling()
        ElMessage.success(`批量质控完成！共检查 ${res.data.caseCount} 份病案，发现 ${res.data.totalDefectCount} 个缺陷`)
      } else if (res.data.status === 'failed') {
        checking.value = false
        stopPolling()
        ElMessage.error('批量质控失败，请重试')
      }
    }
  } catch (error) {
    console.error('查询进度失败:', error)
    // 不中断轮询，继续尝试
  }
}

const handleViewResult = async () => {
  if (!summary.value) {
    ElMessage.warning('请先执行批量质控')
    return
  }
  
  const loading = ElMessage.info('正在加载病案明细，请稍候...')
  
  try {
    const data = {
      periodType: summary.value.periodType,
      year: summary.value.year
    }
    
    if (summary.value.periodType === 'quarter') {
      data.quarter = summary.value.quarter
    }
    
    if (summary.value.periodType === 'month') {
      data.month = summary.value.month
    }
    
    const res = await api.getBatchCases(data)
    
    loading.close()
    
    if (res.code === 200) {
      cases.value = res.data || []
      ElMessage.success(`加载了 ${cases.value.length} 份病案明细`)
    } else {
      ElMessage.error(res.message || '加载明细失败')
    }
  } catch (error) {
    loading.close()
    console.error('加载明细错误:', error)
    ElMessage.error('加载明细失败: ' + error.message)
  }
}

const handleViewDetail = (row) => {
  currentCase.value = row
  detailVisible.value = true
}

const handleReset = () => {
  stopPolling()
  form.value = {
    periodType: 'year',
    year: new Date().getFullYear().toString(),
    quarter: 1,
    month: 1
  }
  checking.value = false
  batchKey.value = null
  status.value = null
  summary.value = null
  cases.value = []
  hasResult.value = false
}

// 组件卸载时停止轮询
onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.batch-check {
  height: 100%;
}
</style>
