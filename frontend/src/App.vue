<template>
  <main class="app-container">
    <!-- 左侧：视频展示 -->
    <div class="viewer-section" v-show="config.showVideo">
      <Viewer :videoSource="videoSource">
        <template #overlay>
          <div class="status-overlay" v-if="!isConnected">
            <span class="status-badge disconnected">未连接服务器</span>
          </div>
        </template>
      </Viewer>
    </div>

    <!-- 右侧：控制面板 -->
    <div class="controller-section">
      <Controller 
        :config="config" 
        @update:config="handleConfigUpdate"
      />
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import Viewer from './components/Viewer.vue';
import Controller from './components/Controller.vue';

// 复用 Controller 中的 Config 接口定义
interface Config {
  enabled: boolean;
  showVideo: boolean;
  mode: 'mouse' | 'scroll';
  mouseSensitivity: number;
  clickGesture: 'pinch' | 'two_finger' | 'three_finger';
  rightClickGesture: 'two_finger' | 'three_finger' | 'pinch';
  fourFingerDrag: boolean;
  scrollSensitivity: number;
  scrollGesture: 'fist' | 'thumbs_up';
  scrollMode: 'vertical' | 'horizontal';
}

// 默认配置
const defaultConfig: Config = {
  enabled: false,
  showVideo: true,
  mode: 'mouse',
  mouseSensitivity: 0.5,
  clickGesture: 'pinch',
  rightClickGesture: 'two_finger',
  fourFingerDrag: false,
  scrollSensitivity: 0.5,
  scrollGesture: 'fist',
  scrollMode: 'horizontal'
};

// 响应式状态
const config = ref<Config>({ ...defaultConfig });
const videoSource = ref<string>('');
const isConnected = ref(false);
let socket: WebSocket | null = null;
let reconnectTimer: number | null = null;

// 初始化 WebSocket 连接
const connectWebSocket = () => {
  // 假设后端运行在 localhost:8000
  const wsUrl = 'ws://localhost:8000/ws';
  
  socket = new WebSocket(wsUrl);
  socket.binaryType = 'arraybuffer'; // 接收二进制视频流

  socket.onopen = () => {
    console.log('WebSocket connected');
    isConnected.value = true;
    // 连接成功后发送当前配置
    sendConfig(config.value);
  };

  socket.onclose = () => {
    console.log('WebSocket disconnected');
    isConnected.value = false;
    socket = null;
    // 尝试重连
    if (!reconnectTimer) {
      reconnectTimer = window.setTimeout(() => {
        reconnectTimer = null;
        connectWebSocket();
      }, 3000);
    }
  };

  socket.onerror = (error) => {
    console.error('WebSocket error:', error);
  };

  socket.onmessage = (event) => {
    if (event.data instanceof ArrayBuffer) {
      // 处理二进制视频帧 (JPEG)
      const blob = new Blob([event.data], { type: 'image/jpeg' });
      const url = URL.createObjectURL(blob);
      
      // 释放旧的 URL 对象以避免内存泄漏
      if (videoSource.value) {
        URL.revokeObjectURL(videoSource.value);
      }
      
      videoSource.value = url;
    } else {
      // 处理文本消息 (可能是后端发来的状态或其他信息)
      try {
        const message = JSON.parse(event.data);
        console.log('Received message:', message);
      } catch (e) {
        console.warn('Received non-JSON text message:', event.data);
      }
    }
  };
};

// 发送配置到后端
const sendConfig = (newConfig: Config) => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({
      type: 'config',
      data: newConfig
    }));
  }
};

// 处理 Controller 的配置更新
const handleConfigUpdate = (newConfig: Config) => {
  config.value = newConfig;
  sendConfig(newConfig);
};

// 生命周期钩子
onMounted(() => {
  connectWebSocket();
});

onUnmounted(() => {
  if (socket) {
    socket.close();
  }
  if (reconnectTimer) {
    clearTimeout(reconnectTimer);
  }
  if (videoSource.value) {
    URL.revokeObjectURL(videoSource.value);
  }
});
</script>

<style scoped>
.app-container {
  position: relative;
  display: flex;
  width: 100vw;
  height: 100vh;
  background-color: #1a1a1a;
  overflow: hidden;
}

.viewer-section {
  width: 100%;
  height: 100%;
  padding: 20px;
  padding-right: 360px; /* 预留右侧控制器的空间 (340px + 20px) */
  box-sizing: border-box;
  display: flex;
  justify-content: center;
  align-items: center;
}

.controller-section {
  position: absolute;
  right: 0;
  top: 0;
  z-index: 10;
  width: 340px; /* 固定宽度 */
  height: 100%;
  padding: 20px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  /* 允许右侧在垂直方向滚动，如果内容过多 */
  overflow-y: auto; 
}

.status-overlay {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  color: white;
}

.status-badge.disconnected {
  background-color: #f44336;
}
</style>
