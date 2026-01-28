<template>
  <div class="viewer-container">
    <div class="video-wrapper">
      <!-- 视频展示区域 -->
      <img 
        v-if="videoSource"
        :src="videoSource" 
        alt="Camera Feed"
        class="video-feed"
      />
      <div v-else class="placeholder">
        <div class="loader"></div>
        <p>等待摄像头信号...</p>
      </div>
    </div>
    
    <!-- 状态覆盖层 (可选，预留位置) -->
    <div class="overlay">
      <slot name="overlay"></slot>
    </div>
  </div>
</template>

<script setup lang="ts">

// 定义 Props
// 接收主组件传来的视频源 URL (通常是后端流式传输的 MJPEG 或 base64 图片)
defineProps<{
  videoSource?: string;
}>();

</script>

<style scoped>
.viewer-container {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: #000;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

.video-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

.video-feed {
  width: 100%;
  height: 100%;
  object-fit: contain; /* 保持宽高比，显示全部内容 */
  /* 如果需要填满容器可改为 cover，但可能会裁剪画面 */
  /* object-fit: cover; */
}

.placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: rgba(255, 255, 255, 0.7);
  gap: 16px;
}

.overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none; /* 让点击穿透到视频层 */
  /* 预留给未来添加手势轨迹绘制等 Canvas 层 */
}

/* 简单的加载动画 */
.loader {
  border: 3px solid rgba(255, 255, 255, 0.1);
  border-left-color: #2196F3;
  border-radius: 50%;
  width: 32px;
  height: 32px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>
