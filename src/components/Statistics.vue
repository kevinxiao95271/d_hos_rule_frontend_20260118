<template>
  <div class="statistics">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px;">质控统计分析</span>
      </template>
      
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="质控统计" name="stats">
          <el-form :inline="true" style="margin-bottom: 20px;">
            <el-form-item label="时间范围类型">
              <el-radio-group v-model="form.periodType" @change="handlePeriodTypeChange">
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
                style="width: 150px;"
              />
            </el-form-item>
            <el-form-item label="季度" v-if="form.periodType === 'quarter'">
              <el-select v-model="form.quarter" placeholder="选择季度" style="width: 150px;">
                <el-option label="第一季度" :value="1" />
                <el-option label="第二季度" :value="2" />
                <el-option label="第三季度" :value="3" />
                <el-option label="第四季度" :value="4" />
              </el-select>
            </el-form-item>
            <el-form-item label="月份" v-if="form.periodType === 'month'">
              <el-select v-model="form.month" placeholder="选择月份" style="width: 150px;">
                <el-option v-for="m in 12" :key="m" :label="`${m}月`" :value="m" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadStats" :loading="loading" :icon="Search">
                查询
              </el-button>
            </el-form-item>
          </el-form>
          
          <el-table :data="statsData" border stripe v-loading="loading">
            <el-table-column label="时间" width="200">
              <template #default="{ row }">
                {{ getTimeText(row) }}
              </template>
            </el-table-column>
            <el-table-column prop="caseCount" label="病案数量" width="120">
              <template #default="{ row }">
                <el-tag type="primary">{{ row.caseCount }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="totalDefectCount" label="总缺陷数" width="120">
              <template #default="{ row }">
                <el-tag type="danger">{{ row.totalDefectCount }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="avgDefect" label="平均缺陷" width="120">
              <template #default="{ row }">
                <span style="font-weight: bold; color: #E6A23C;">{{ row.avgDefect?.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="avgScore" label="平均得分" width="120">
              <template #default="{ row }">
                <span :style="{ fontWeight: 'bold', color: getScoreColor(row.avgScore) }">
                  {{ row.avgScore?.toFixed(2) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="说明" min-width="250">
              <template #default="{ row }">
                平均缺陷 = 总缺陷数({{ row.totalDefectCount }}) / 病案总数({{ row.caseCount }}) = {{ row.avgDefect?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" size="small" @click="handleViewDefects(row)" :icon="View">
                  查看缺陷
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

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
          <el-descriptions-item label="Cross总缺陷数">
            <el-tag type="warning">{{ defectStats.crossDefectCount || 0 }}</el-tag>
            <span v-if="defectStats.crossTotalDeduct" style="margin-left: 5px; color: #F56C6C;">(扣 {{ defectStats.crossTotalDeduct }} 分)</span>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">按字段分组的缺陷统计</el-divider>

        <div v-if="fieldDefectList.length > 0">
          <el-collapse v-model="activeCollapse">
            <el-collapse-item 
              v-for="field in fieldDefectList" 
              :key="field.fieldCode" 
              :name="field.fieldCode"
            >
              <template #title>
                <div style="display: flex; align-items: center; width: 100%; padding: 10px 0;">
                  <div style="flex: 1; display: flex; align-items: center;">
                    <el-tag type="info" style="margin-right: 10px;">{{ field.fieldCode }}</el-tag>
                    <span style="font-weight: bold; margin-right: 15px;">{{ field.fieldName }}</span>
                    <el-tag type="danger" style="margin-right: 10px;">缺陷: {{ field.defectCount }}</el-tag>
                    <el-tag type="warning" style="margin-right: 10px;">规则: {{ field.ruleCount }}</el-tag>
                    <span style="color: #F56C6C; font-weight: bold;">扣分: {{ field.totalDeduct }}</span>
                  </div>
                </div>
              </template>
              
              <div style="padding: 15px; background-color: #f8f9fa; border-radius: 4px;">
                <div style="margin-bottom: 15px;">
                  <el-text type="primary" style="font-weight: bold; font-size: 16px;">
                    字段 {{ field.fieldCode }} ({{ field.fieldName }}) 触犯的规则详情：
                  </el-text>
                  <el-text type="info" style="margin-left: 10px;">
                    共 {{ field.rules?.length || 0 }} 条规则
                  </el-text>
                </div>
                
                <div v-if="field.rules && field.rules.length > 0">
                  <el-table :data="field.rules" border size="small" row-key="ruleCode">
                    <el-table-column type="expand" width="50">
                      <template #default="{ row: ruleRow }">
                        <div style="padding: 15px; background-color: #fafafa;">
                          <div style="margin-bottom: 10px;">
                            <el-text type="primary" style="font-weight: bold; font-size: 14px;">
                              触犯规则 {{ ruleRow.ruleCode }} 的病案详情：
                            </el-text>
                            <el-text type="info" style="margin-left: 10px;">
                              共 {{ ruleRow.cases?.length || 0 }} 份病案
                            </el-text>
                          </div>
                          
                          <el-table :data="ruleRow.cases" border size="mini" max-height="300">
                            <el-table-column type="index" label="序号" width="50" />
                            <el-table-column prop="mrKey" label="病案标识" width="150" />
                            <el-table-column prop="a48" label="病案号" width="120" />
                            <el-table-column prop="a49" label="住院次数" width="100" />
                            <el-table-column prop="b15" label="时间" width="160" />
                            <el-table-column prop="actualValue" label="实际值" width="120">
                              <template #default="{ row: caseRow }">
                                <el-text type="danger" style="font-weight: bold;">
                                  {{ caseRow.actualValue || '空值' }}
                                </el-text>
                              </template>
                            </el-table-column>
                            <el-table-column prop="expectedValue" label="预期值" width="150" />
                            <el-table-column prop="deductScore" label="扣分" width="80">
                              <template #default="{ row: caseRow }">
                                <span style="color: #F56C6C; font-weight: bold;">{{ caseRow.deductScore }}</span>
                              </template>
                            </el-table-column>
                          </el-table>
                        </div>
                      </template>
                    </el-table-column>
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
                        <span style="color: #F56C6C; font-weight: bold;">{{ ruleRow.totalDeduct.toFixed(1) }}</span>
                      </template>
                    </el-table-column>
                    <el-table-column label="操作说明" width="150">
                      <template #default="{ row: ruleRow }">
                        <el-text type="info" size="small">
                          点击左侧 ▶ 查看 {{ ruleRow.cases?.length || 0 }} 份病案
                        </el-text>
                      </template>
                    </el-table-column>
                  </el-table>
                </div>
                
                <div v-else>
                  <el-empty description="暂无规则数据" :image-size="60" />
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
        
        <div v-else>
          <el-empty description="暂无缺陷数据" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, View, ArrowRight } from '@element-plus/icons-vue'
import api from '../api'

const activeTab = ref('stats')
const loading = ref(false)
const defectLoading = ref(false)
const defectDialogVisible = ref(false)

// 统一的表单对象
const form = ref({
  periodType: 'year',
  year: new Date().getFullYear().toString(),
  quarter: 1,
  month: 1
})

const statsData = ref([])
const defectStats = ref(null)
const currentPeriod = ref(null)
const fieldDefectList = ref([])
const activeCollapse = ref([])

const getScoreColor = (score) => {
  if (score >= 90) return '#67C23A'
  if (score >= 80) return '#E6A23C'
  if (score >= 60) return '#F56C6C'
  return '#909399'
}

const getPeriodText = (period) => {
  if (!period) return ''
  if (period.periodType === 'year') return `${period.year}年`
  if (period.periodType === 'quarter') return `${period.year}年第${period.quarter}季度`
  if (period.periodType === 'month') return `${period.year}年${period.month}月`
  return ''
}

const getTimeText = (row) => {
  if (row.periodType === 'year') return `${row.year}年`
  if (row.periodType === 'quarter') return `${row.year}年第${row.quarter}季度`
  if (row.periodType === 'month') return `${row.year}年${row.month}月`
  return ''
}

const handlePeriodTypeChange = () => {
  // 清空数据，等待用户手动查询
  statsData.value = []
}

// 统一的加载统计数据函数
const loadStats = async () => {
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
  
  loading.value = true
  statsData.value = []
  
  try {
    const year = parseInt(form.value.year)
    
    if (form.value.periodType === 'year') {
      // 按年查询
      const data = {
        periodType: 'year',
        year: year
      }
      
      const res = await api.getBatchSummary(data)
      
      if (res.code === 200 && res.data) {
        statsData.value = [res.data]
        if (res.data.caseCount === 0) {
          ElMessage.info('该年份暂无数据')
        } else {
          ElMessage.success('加载成功')
        }
      } else {
        ElMessage.error(res.message || '加载失败')
      }
    } else if (form.value.periodType === 'quarter') {
      // 按季度查询
      const promises = []
      
      for (let q = 1; q <= 4; q++) {
        promises.push(
          api.getBatchSummary({
            periodType: 'quarter',
            year: year,
            quarter: q
          })
        )
      }
      
      const results = await Promise.all(promises)
      
      statsData.value = results
        .filter(res => res.code === 200 && res.data && res.data.caseCount > 0)
        .map(res => res.data)
      
      if (statsData.value.length === 0) {
        ElMessage.info('该年份暂无季度数据')
      } else {
        ElMessage.success(`加载了 ${statsData.value.length} 个季度的数据`)
      }
    } else if (form.value.periodType === 'month') {
      // 按月查询
      const promises = []
      
      for (let m = 1; m <= 12; m++) {
        promises.push(
          api.getBatchSummary({
            periodType: 'month',
            year: year,
            month: m
          })
        )
      }
      
      const results = await Promise.all(promises)
      
      statsData.value = results
        .filter(res => res.code === 200 && res.data && res.data.caseCount > 0)
        .map(res => res.data)
      
      if (statsData.value.length === 0) {
        ElMessage.info('该年份暂无月度数据')
      } else {
        ElMessage.success(`加载了 ${statsData.value.length} 个月的数据`)
      }
    }
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 查看缺陷详情
const handleViewDefects = async (row) => {
  defectDialogVisible.value = true
  defectLoading.value = true
  defectStats.value = null
  fieldDefectList.value = []
  
  currentPeriod.value = {
    periodType: row.periodType,
    year: row.year,
    quarter: row.quarter,
    month: row.month
  }
  
  try {
    const data = {
      periodType: row.periodType,
      year: row.year
    }
    
    if (row.periodType === 'quarter') {
      data.quarter = row.quarter
    }
    
    if (row.periodType === 'month') {
      data.month = row.month
    }
    
    // 获取批量明细
    const res = await api.getBatchCases(data)
    
    if (res.code === 200 && res.data) {
      const cases = res.data
      
      // 汇总统计
      defectStats.value = {
        caseCount: cases.length,
        totalDefectCount: cases.reduce((sum, c) => sum + (c.defectCount || 0), 0),
        crossDefectCount: cases.reduce((sum, c) => sum + (c.crossDefectCount || 0), 0),
        crossTotalDeduct: cases.reduce((sum, c) => sum + (c.crossTotalDeduct || 0), 0)
      }
      
      // 按字段汇总缺陷
      const fieldMap = {}
      
      cases.forEach(caseData => {
        if (caseData.defectsByField) {
          Object.keys(caseData.defectsByField).forEach(fieldCode => {
            const defects = caseData.defectsByField[fieldCode]
            
            if (!fieldMap[fieldCode]) {
              fieldMap[fieldCode] = {
                fieldCode: fieldCode,
                fieldName: defects[0]?.fieldName || fieldCode,
                defectCount: 0,
                totalDeduct: 0,
                ruleMap: {}
              }
            }
            
            defects.forEach(defect => {
              fieldMap[fieldCode].defectCount++
              fieldMap[fieldCode].totalDeduct += Math.abs(defect.deductScore || 0)
              
              const ruleCode = defect.ruleCode
              if (!fieldMap[fieldCode].ruleMap[ruleCode]) {
                fieldMap[fieldCode].ruleMap[ruleCode] = {
                  ruleCode: ruleCode,
                  ruleDescription: defect.ruleDescription,
                  count: 0,
                  totalDeduct: 0,
                  cases: [] // 新增：保存触犯该规则的病案详情
                }
              }
              
              fieldMap[fieldCode].ruleMap[ruleCode].count++
              fieldMap[fieldCode].ruleMap[ruleCode].totalDeduct += Math.abs(defect.deductScore || 0)
              
              // 新增：保存病案详情
              fieldMap[fieldCode].ruleMap[ruleCode].cases.push({
                mrKey: caseData.mrKey,
                a48: caseData.a48,
                a49: caseData.a49,
                b15: caseData.b15,
                actualValue: defect.actualValue,
                expectedValue: defect.expectedValue,
                deductScore: defect.deductScore
              })
            })
          })
        }
      })
      
      // 转换为列表
      fieldDefectList.value = Object.values(fieldMap).map(field => ({
        fieldCode: field.fieldCode,
        fieldName: field.fieldName,
        defectCount: field.defectCount,
        ruleCount: Object.keys(field.ruleMap).length,
        totalDeduct: field.totalDeduct.toFixed(1),
        rules: Object.values(field.ruleMap).sort((a, b) => b.count - a.count)
      })).sort((a, b) => b.defectCount - a.defectCount)
      
      console.log('fieldDefectList:', fieldDefectList.value)
      ElMessage.success(`加载了 ${fieldDefectList.value.length} 个字段的缺陷统计`)
    } else {
      ElMessage.error(res.message || '加载失败')
    }
  } catch (error) {
    console.error('加载缺陷详情失败:', error)
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    defectLoading.value = false
  }
}

// 调试函数
const debugRow = (row) => {
  console.log('调试行数据:', row)
  console.log('rules数组:', row.rules)
  console.log('rules长度:', row.rules?.length)
  ElMessage.info(`字段 ${row.fieldCode} 有 ${row.rules?.length || 0} 条规则`)
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.statistics {
  height: 100%;
}
</style>
