<template>
  <div class="single-check">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px;">单个病案质控</span>
      </template>
      
      <el-form :model="form" label-width="120px" style="max-width: 600px;">
        <el-form-item label="病案号 A48">
          <el-input v-model="form.a48" placeholder="请输入病案号" />
        </el-form-item>
        <el-form-item label="住院次数 A49">
          <el-input v-model="form.a49" placeholder="请输入住院次数" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleCheck" :loading="checking" :icon="Search">
            开始质控
          </el-button>
          <el-button @click="handleReset" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="result" style="margin-top: 20px;">
      <template #header>
        <span style="font-weight: bold; font-size: 16px;">质控结果</span>
      </template>
      
      <el-descriptions :column="2" border>
        <el-descriptions-item label="病案标识">{{ result.mrKey }}</el-descriptions-item>
        <el-descriptions-item label="时间">{{ result.b15 }}</el-descriptions-item>
        <el-descriptions-item label="最终得分">
          <span :style="{ color: getScoreColor(result.finalScore), fontSize: '20px', fontWeight: 'bold' }">
            {{ result.finalScore }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="总扣分">
          <span style="color: #F56C6C; font-weight: bold;">{{ result.totalDeduct }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="普通规则违规">
          <el-tag type="danger">{{ result.defectCount }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="Cross规则违规">
          <el-tag type="warning">{{ result.crossDefectCount || 0 }}</el-tag>
          <span style="margin-left: 10px; color: #F56C6C; font-weight: bold;" v-if="result.crossTotalDeduct">
            (扣 {{ result.crossTotalDeduct }} 分)
          </span>
        </el-descriptions-item>
      </el-descriptions>

      <div v-if="result.crossDefects && result.crossDefects.length > 0" style="margin-top: 20px;">
        <el-divider content-position="left">Cross规则违规 (多字段逻辑问题)</el-divider>
        <el-table :data="result.crossDefects" border stripe style="width: 100%">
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
      
      <el-collapse v-if="Object.keys(result.defectsByField || {}).length > 0">
        <el-collapse-item v-for="(defects, field) in result.defectsByField" :key="field" :name="field">
          <template #title>
            <div style="display: flex; align-items: center; width: 100%;">
              <el-tag type="warning" style="margin-right: 10px;">{{ field }}</el-tag>
              <span style="flex: 1;">{{ defects[0]?.fieldName }}</span>
              <el-badge :value="defects.length" type="danger" style="margin-right: 20px;" />
            </div>
          </template>
          
          <el-table :data="defects" border>
            <el-table-column prop="ruleDescription" label="规则说明" min-width="300" />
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

      <el-divider content-position="left">所有缺陷明细</el-divider>
      
      <el-table :data="result.allDefects" border stripe v-if="result.allDefects && result.allDefects.length > 0">
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="fieldCode" label="字段编码" width="100" />
        <el-table-column prop="fieldName" label="字段名称" width="150" />
        <el-table-column prop="ruleDescription" label="规则说明" min-width="250" show-overflow-tooltip />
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
      
      <el-empty v-else description="无缺陷，质控通过！" />
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import api from '../api'

const form = ref({
  a48: '',
  a49: ''
})

const result = ref(null)
const checking = ref(false)

const getScoreColor = (score) => {
  if (score >= 90) return '#67C23A'
  if (score >= 80) return '#E6A23C'
  if (score >= 60) return '#F56C6C'
  return '#909399'
}

const handleCheck = async () => {
  if (!form.value.a48 || !form.value.a49) {
    ElMessage.warning('请输入完整的病案号')
    return
  }
  
  // 模拟数据测试逻辑
  if (form.value.a48 === 'TEST' && form.value.a49 === 'CROSS') {
    checking.value = true
    setTimeout(() => {
      result.value = {
        mrKey: "TEST_CASE_001",
        b15: "2024-01-01",
        finalScore: 76.0,
        defectCount: 1,
        totalDeduct: 4.0,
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
        },
        allDefects: [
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
      checking.value = false
      ElMessage.success('已加载测试数据')
    }, 500)
    return
  }
  
  checking.value = true
  result.value = null
  
  try {
    const res = await api.checkSingle(form.value.a48, form.value.a49)
    if (res.code === 200) {
      result.value = res.data
      ElMessage.success('质控完成')
    } else {
      ElMessage.error(res.message || '质控失败')
    }
  } catch (error) {
    ElMessage.error('质控失败: ' + error.message)
  } finally {
    checking.value = false
  }
}

const handleReset = () => {
  form.value = { a48: '', a49: '' }
  result.value = null
}
</script>

<style scoped>
.single-check {
  height: 100%;
}
</style>
