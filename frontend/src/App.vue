<!-- 根组件 -->
<template>
  <router-view />
</template>

<script setup>
</script>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
html, body, #app {
  width: 100%;
  height: 100%;
  font-family: 'Microsoft YaHei', 'PingFang SC', 'Helvetica Neue', Arial, sans-serif;
}
/* Element Plus全局覆盖 - 下拉菜单宽度自适应 */
.el-select-dropdown {
  min-width: 120px !important;
  max-width: 300px !important;
}
/* 表格不固定列宽 */
.el-table .el-table__header th {
  white-space: nowrap;
}
/* 滚动条美化 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
</style>
