# 批量质控异步化更新

## 更新时间
2026-01-16

## 更新原因
根据后端文档说明，批量质控已改为异步执行方式。大批量数据（如一个月几千份病案）可能需要10分钟以上才能执行完成，同步方式会导致HTTP请求超时。

## 核心变化

### 之前（同步方式）❌
```
用户点击"开始批量质控"
  ↓
前端发送请求并等待
  ↓
后端处理完成（可能超时）
  ↓
返回完整结果
```

**问题**：
- 大批量数据会超时
- 用户长时间等待无反馈
- 体验差

### 现在（异步方式）✅
```
用户点击"开始批量质控"
  ↓
前端发送请求（立即返回batchKey）
  ↓
后端异步处理
  ↓
前端每2秒轮询进度
  ↓
实时更新UI显示
  ↓
完成后停止轮询
```

**优势**：
- 不会超时
- 实时进度反馈
- 用户体验好


## API变化

### 1. 启动批量质控（已改为异步）
**接口**: `POST /api/qc/check/batch`

**响应（立即返回）**:
```json
{
  "code": 200,
  "data": {
    "batchKey": "2023_M1",      // ⭐ 用于后续查询进度
    "status": "processing",      // 状态：processing
    "progress": 0,               // 进度：0%
    "caseCount": 0,
    "totalDefectCount": 0,
    "elapsedSeconds": 0
  }
}
```

### 2. 查询批量质控状态（新增）
**接口**: `GET /api/qc/batch/status/{batchKey}`

**响应（进行中）**:
```json
{
  "code": 200,
  "data": {
    "batchKey": "2023_M1",
    "status": "processing",
    "progress": 53,              // 进度53%
    "caseCount": 50,             // 已完成50份
    "totalDefectCount": 150,
    "elapsedSeconds": 45
  }
}
```

**响应（已完成）**:
```json
{
  "code": 200,
  "data": {
    "status": "completed",       // ⭐ 已完成
    "progress": 100,
    "caseCount": 94,
    "totalDefectCount": 276,
    "avgDefect": 2.94,
    "avgScore": 88.26,
    "elapsedSeconds": 45
  }
}
```


## 前端实现要点

### 1. 启动任务
```javascript
const handleCheck = async () => {
  // 调用启动接口（立即返回）
  const res = await api.checkBatch(data)
  
  if (res.code === 200) {
    batchKey.value = res.data.batchKey  // 保存批次键
    status.value = res.data
    startPolling()  // 开始轮询
  }
}
```

### 2. 轮询进度
```javascript
const startPolling = () => {
  pollingTimer = setInterval(async () => {
    await fetchStatus()
  }, 2000)  // 每2秒查询一次
}

const fetchStatus = async () => {
  const res = await api.getBatchStatus(batchKey.value)
  
  if (res.code === 200) {
    status.value = res.data
    
    if (res.data.status === 'completed') {
      stopPolling()  // 完成后停止轮询
      ElMessage.success('批量质控完成！')
    }
  }
}
```

### 3. 停止轮询
```javascript
const stopPolling = () => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
    pollingTimer = null
  }
}

// 组件卸载时停止
onUnmounted(() => {
  stopPolling()
})
```


## 界面变化

### 进度显示
- 实时进度条（0-100%）
- 任务状态标签（处理中/已完成/失败）
- 已完成病案数
- 总缺陷数
- 已执行时间

### 按钮状态
- 质控进行中：按钮禁用，显示"质控进行中..."
- 质控完成：启用"查看结果"按钮

## 修改文件清单

1. ✅ `src/components/BatchCheck.vue` - 重写为异步轮询方式
2. ✅ `src/api/index.js` - 添加getBatchStatus接口
3. ✅ `test_async_batch.py` - 异步批量质控测试脚本

## 测试验证

### 前端测试
1. 访问 http://localhost:4103
2. 进入批量质控页面
3. 选择2020年1月
4. 点击"开始批量质控"
5. 观察：
   - 任务立即启动（< 1秒）
   - 进度条自动更新
   - 统计数据实时更新
   - 完成后显示成功提示

### 后端测试
```bash
python test_async_batch.py
```

## 预期效果

- ✅ 启动立即返回（< 1秒）
- ✅ 自动轮询进度（每2秒）
- ✅ 实时显示进度和统计
- ✅ 完成后自动停止轮询
- ✅ 不会超时
- ✅ 用户体验良好

---

**更新状态**: ✅ 已完成  
**测试状态**: ⏳ 待验证  
**文档版本**: 1.0  
**更新日期**: 2026-01-16
