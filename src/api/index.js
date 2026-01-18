import axios from 'axios'

const api = axios.create({
  baseURL: '/api/qc',
  timeout: 30000
})

api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default {
  // 获取所有规则
  getRules() {
    return api.get('/rules')
  },
  
  // 按状态获取规则
  getRulesByStatus(status) {
    return api.get(`/rules/status/${status}`)
  },
  
  // 获取规则详情
  getRuleDetail(id) {
    return api.get(`/rules/${id}`)
  },
  
  // 搜索规则
  searchRules(params) {
    return api.get('/rules/search', { params })
  },
  
  // 更新规则
  updateRule(data) {
    return api.put('/rules', data)
  },
  
  // 更新规则状态
  updateRuleStatus(id, status) {
    return api.put(`/rules/${id}/status`, null, { params: { status } })
  },
  
  // 规则试运行
  testRule(data) {
    return api.post('/rules/test', data)
  },
  
  // 单个病案质控
  checkSingle(a48, a49) {
    return api.post('/check/single', null, { params: { a48, a49 } })
  },
  
  // 批量质控（异步启动，立即返回）
  checkBatch(data) {
    return api.post('/check/batch', data)
  },
  
  // 查询批量质控状态（新增）
  getBatchStatus(batchKey) {
    return api.get(`/batch/status/${batchKey}`)
  },
  
  // 获取单个病案结果
  getCaseResult(a48, a49) {
    return api.get('/result/case', { params: { a48, a49 } })
  },
  
  // 获取批量汇总
  getBatchSummary(data) {
    return api.post('/result/batch/summary', data)
  },
  
  // 获取批量明细（增加超时时间）
  getBatchCases(data) {
    return api.post('/result/batch/cases', data, { timeout: 120000 })
  },
  
  // 字典API
  // 查询字典数据
  queryDict(data) {
    return api.post('/dict/query', data, { baseURL: '/api/dict' })
  },
  
  // 获取所有字典类型
  getDictTypes() {
    return api.get('/dict/types', { baseURL: '/api/dict' })
  },
  
  // 获取字典类型名称映射
  getDictTypeNames() {
    return api.get('/dict/type-names', { baseURL: '/api/dict' })
  },
  
  // 按类型获取字典
  getDictByType(dictTypeCode) {
    return api.get(`/dict/type/${dictTypeCode}`, { baseURL: '/api/dict' })
  },
  
  // 搜索字段
  searchField(fieldName) {
    return api.get('/dict/field/search', { 
      params: { fieldName },
      baseURL: '/api/dict'
    })
  }
}
