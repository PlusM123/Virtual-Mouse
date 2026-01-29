<template>
  <div class="controller-container">
    <div class="header">
      <h3>控制面板</h3>
    </div>
    
    <!-- 顶部全局控制 -->
    <div class="control-group top-controls">
      <div class="control-item">
        <label>是否启用</label>
        <label class="switch">
          <input 
            type="checkbox" 
            :checked="localConfig.enabled"
            @change="updateConfig('enabled', ($event.target as HTMLInputElement).checked)"
          >
          <span class="slider round"></span>
        </label>
      </div>

      <div class="control-item">
        <label>视频显示</label>
        <label class="switch">
          <input 
            type="checkbox" 
            :checked="localConfig.showVideo"
            @change="updateConfig('showVideo', ($event.target as HTMLInputElement).checked)"
          >
          <span class="slider round"></span>
        </label>
      </div>

      <div class="control-item">
        <label>模式选择</label>
        <select 
          :value="localConfig.mode"
          @change="updateConfig('mode', ($event.target as HTMLSelectElement).value as Config['mode'])"
        >
          <option value="mouse">鼠标模式</option>
          <option value="scroll">翻页模式</option>
        </select>
      </div>
    </div>

    <hr class="divider" />

    <!-- 鼠标模式设置 -->
    <div v-if="localConfig.mode === 'mouse'" class="mode-settings">
      <h4>鼠标模式设置</h4>
      
      <div class="control-item">
        <label>鼠标灵敏度: {{ localConfig.mouseSensitivity }}</label>
        <input 
          type="range" 
          min="0.1" 
          max="1" 
          step="0.1"
          :value="localConfig.mouseSensitivity"
          @input="updateConfig('mouseSensitivity', parseFloat(($event.target as HTMLInputElement).value))"
        >
      </div>

      <div class="control-item">
        <label>点击逻辑</label>
        <select 
          :value="localConfig.clickGesture"
          @change="updateConfig('clickGesture', ($event.target as HTMLSelectElement).value as Config['clickGesture'])"
        >
          <option 
            v-for="gesture in availableGestures" 
            :key="gesture.value" 
            :value="gesture.value"
            :disabled="localConfig.rightClickGesture === gesture.value"
          >
            {{ gesture.label }}
          </option>
        </select>
      </div>

      <div class="control-item">
        <label>右键逻辑</label>
        <select 
          :value="localConfig.rightClickGesture"
          @change="updateConfig('rightClickGesture', ($event.target as HTMLSelectElement).value as Config['rightClickGesture'])"
        >
          <option 
            v-for="gesture in availableGestures" 
            :key="gesture.value" 
            :value="gesture.value"
            :disabled="localConfig.clickGesture === gesture.value"
          >
            {{ gesture.label }}
          </option>
        </select>
      </div>

      <div class="control-item">
        <label>四指拖动</label>
        <label class="switch">
          <input 
            type="checkbox" 
            :checked="localConfig.fourFingerDrag"
            @change="updateConfig('fourFingerDrag', ($event.target as HTMLInputElement).checked)"
          >
          <span class="slider round"></span>
        </label>
      </div>
    </div>

    <!-- 翻页模式设置 -->
    <div v-if="localConfig.mode === 'scroll'" class="mode-settings">
      <h4>翻页模式设置</h4>
      
      <div class="control-item">
        <label>滑动灵敏度: {{ localConfig.scrollSensitivity }}</label>
        <input 
          type="range" 
          min="0.1" 
          max="1" 
          step="0.1"
          :value="localConfig.scrollSensitivity"
          @input="updateConfig('scrollSensitivity', parseFloat(($event.target as HTMLInputElement).value))"
        >
      </div>

      <div class="control-item">
        <label>滚动模式</label>
        <select 
          :value="localConfig.scrollMode"
          @change="updateConfig('scrollMode', ($event.target as HTMLSelectElement).value as Config['scrollMode'])"
        >
          <option value="vertical">上下滑动</option>
          <option value="horizontal">左右翻页</option>
        </select>
      </div>

      <div class="control-item" v-if="localConfig.scrollMode === 'horizontal'">
        <label>翻页逻辑</label>
        <select 
          :value="localConfig.scrollGesture"
          @change="updateConfig('scrollGesture', ($event.target as HTMLSelectElement).value as Config['scrollGesture'])"
        >
          <option value="fist">握拳</option>
          <option value="thumbsUp">点赞</option>
        </select>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, watch } from 'vue';

// 定义配置接口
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
  scrollMode: 'vertical' | 'horizontal'
}

// 定义 Props
const props = withDefaults(defineProps<{
  config?: Config
}>(), {
  config: () => ({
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
  })
});

// 定义 Emits
const emit = defineEmits<{
  (e: 'update:config', config: Config): void
}>();

// 本地响应式数据，初始化为 props 的副本
const localConfig = reactive<Config>({ ...props.config });

// 监听 props 变化，同步到 localConfig (单向数据流)
watch(() => props.config, (newVal) => {
  Object.assign(localConfig, newVal);
}, { deep: true });

// 可用的手势选项
const availableGestures = [
  { label: '捏合', value: 'pinch' },
  { label: '双指', value: 'two_finger' },
  { label: '三指', value: 'three_finger' },
  { label: '无', value: 'none' }
] as const;

// 更新配置并触发事件
const updateConfig = <K extends keyof Config>(key: K, value: Config[K]) => {
  localConfig[key] = value;
  
  emit('update:config', { ...localConfig });
};

</script>

<style scoped>
.controller-container {
  background-color: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  width: 300px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  color: #333;
}

.header h3 {
  margin: 0 0 15px 0;
  text-align: center;
  font-size: 1.2rem;
  color: #2c3e50;
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.control-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.control-item label {
  font-size: 0.9rem;
  font-weight: 500;
}

.divider {
  border: 0;
  height: 1px;
  background: #eee;
  margin: 15px 0;
}

.mode-settings h4 {
  margin: 0 0 12px 0;
  font-size: 1rem;
  color: #666;
}

/* 样式化 Select */
select {
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid #ccc;
  background-color: white;
  font-size: 0.9rem;
  width: 120px;
}

/* 样式化 Range Input */
input[type=range] {
  width: 120px;
}

/* 开关样式 (Switch) */
.switch {
  position: relative;
  display: inline-block;
  width: 40px;
  height: 20px;
}

.switch input { 
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: .4s;
}

.slider:before {
  position: absolute;
  content: "";
  height: 16px;
  width: 16px;
  left: 2px;
  bottom: 2px;
  background-color: white;
  transition: .4s;
}

input:checked + .slider {
  background-color: #2196F3;
}

input:focus + .slider {
  box-shadow: 0 0 1px #2196F3;
}

input:checked + .slider:before {
  transform: translateX(20px);
}

.slider.round {
  border-radius: 34px;
}

.slider.round:before {
  border-radius: 50%;
}
</style>
