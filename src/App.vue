<template>
  <div id="app">
    <el-container style="height: 100vh">
      <el-header style="background: #409EFF; color: white; display: flex; align-items: center; padding: 0 20px;">
        <h2 style="margin: 0;">医疗病案质控系统</h2>
      </el-header>
      <el-container>
        <el-aside width="200px" style="background: #f5f7fa; padding: 20px 0;">
          <el-menu :default-active="activeMenu" @select="handleMenuSelect">
            <el-menu-item index="rules">
              <el-icon><Document /></el-icon>
              <span>规则管理</span>
            </el-menu-item>
            <el-menu-item index="single">
              <el-icon><Search /></el-icon>
              <span>单个质控</span>
            </el-menu-item>
            <el-menu-item index="batch">
              <el-icon><Files /></el-icon>
              <span>批量质控</span>
            </el-menu-item>
            <el-menu-item index="statistics">
              <el-icon><DataAnalysis /></el-icon>
              <span>统计分析</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main style="padding: 20px;">
          <RuleManagement v-if="activeMenu === 'rules'" />
          <SingleCheck v-if="activeMenu === 'single'" />
          <BatchCheck v-if="activeMenu === 'batch'" />
          <Statistics v-if="activeMenu === 'statistics'" />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import RuleManagement from './components/RuleManagement.vue'
import SingleCheck from './components/SingleCheck.vue'
import BatchCheck from './components/BatchCheck.vue'
import Statistics from './components/Statistics.vue'

const activeMenu = ref('rules')

const handleMenuSelect = (index) => {
  activeMenu.value = index
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Microsoft YaHei', Arial, sans-serif;
}
</style>
