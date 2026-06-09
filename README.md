<div align="center">

# 🖐️ Gesture-Particle — 手势识别粒子交互系统

**用你的手，指挥万颗星辰汇聚成爱**

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hand_Landmarker-00C853?style=flat-square&logo=google&logoColor=white)](https://ai.google.dev/edge/mediapipe)
[![Three.js](https://img.shields.io/badge/Three.js-r128-000000?style=flat-square&logo=threedotjs&logoColor=white)](https://threejs.org/)
[![WebSocket](https://img.shields.io/badge/WebSocket-ws-4353FF?style=flat-square&logo=socketdotio&logoColor=white)](https://websockets.readthedocs.io/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

</div>

---

## 📸 演示

> *建议录制一段演示 GIF 放在此处，展示从「OK 手势唤醒粒子」→「半心手势汇聚爱心」→「心跳蓄力」→「爆炸」→「终幕爱心雨」的完整流程。*

---

## ✨ 特性亮点

- 🎯 **实时手部追踪** — 基于 MediaPipe Hand Landmarker，21 个关键点 3D 坐标精准定位，并在屏幕上实时渲染骨架线
- ✌️ **两种自定义手势** — OK 手势（拇食指捏合）唤醒粒子；半心手势（四指并拢、拇指向下）触发爱心汇聚
- 🌌 **15000 流光粒子** — 布朗运动 → 优雅汇聚成爱心 → 有机心跳脉动 → 蓄力膨胀 → 华丽爆炸 → 终幕 3D 爱心雨
- 🧵 **WebSocket 低延迟通信** — 前端降采样截图 → 二进制协议发送，后端毫秒级返回识别结果
- 🎨 **Three.js 双层场景叠加** — 粒子层 + 手部骨架层独立渲染，手动 `clear()` 控制各层透明度
- 📱 **响应式适配** — `object-fit: cover` 坐标补偿 + 窗口 resize 自适应，横竖屏均可用

---

## 🏗️ 系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                   浏览器前端 (or_camera.html)                   │
│                                                               │
│  ┌───────────┐   ┌───────────────┐   ┌─────────────────────┐ │
│  │  摄像头     │──▶│ WebGLRender   │──▶│ WebSocket 发送       │ │
│  │ getUserMedia│   │ Target 降采样  │   │ 8B头 + RGBA (≤256px)│ │
│  └───────────┘   └───────────────┘   └──────────┬──────────┘ │
│                                                  │            │
│  ┌───────────┐   ┌───────────────┐   ┌──────────▼──────────┐ │
│  │ 终幕场景   │◀──│   状态机       │◀──│ WebSocket 接收       │ │
│  │ loveV3    │   │ IDLE→APPEAR   │   │ JSON {hands,gesture} │ │
│  └───────────┘   │ →FAST→HEART   │   └─────────────────────┘ │
│                   │ →EXPLODE→FINAL│                            │
│  ┌───────────┐   └──────┬────────┘                            │
│  │ 粒子系统   │◀─────────┘                                     │
│  │ 15000点   │   布朗运动 / 爱心汇聚 / 心跳 / 爆炸              │
│  └───────────┘                                                │
└──────────────────────────────────────────────────────────────┘
                            │
                   WebSocket ws://localhost:8765
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                  Python 后端 (server.py)                       │
│                                                               │
│  ┌────────────────┐   ┌─────────────────┐   ┌──────────────┐ │
│  │ WebSocket 接收   │──▶│ MediaPipe        │──▶│ 手势分类      │ │
│  │ RGBA → mp.Image │   │ HandLandmarker   │   │ OK / 半心     │ │
│  └────────────────┘   │ (VIDEO 模式)      │   └──────┬───────┘ │
│                       └─────────────────┘          │         │
│                              ┌─────────────────────▼────────┐ │
│                              │ JSON 响应                      │ │
│                              │ {hands, handedness,           │ │
│                              │  gesture, gesture_hand}       │ │
│                              └──────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

---

## 📂 目录结构

```
gesture_identify_system/
├── server.py               # ★ 核心 — WebSocket + MediaPipe 后端
├── or_camera.html          # ★ 核心 — 前端主界面（最终集成版）
├── hand_landmarker.task    # ★ 核心 — MediaPipe 模型文件（需自行下载）
│
├── lizi.html               # 原型1 — 基础粒子系统验证
├── liziV2.html             # 原型2 — 粒子布朗运动 + 颜色随机漫步
├── 2hear.html              # 原型3 — 爱心形状绘制验证
├── 2hearclam.html          # 原型4 — 爱心粒子 + 颜色流光算法
├── 2hearbaozhaV1.html      # 原型5 — 心跳 + 爆炸效果 v1
├── 2hearbaozhaV2.html      # 原型6 — 心跳 + 蓄力膨胀 + 爆炸 v2
├── loveV3.html             # 原型7 — 终幕 3D 爱心 + 文字弹幕
└── README.md               # 📄 本文档
```

> 原型文件记录了项目从零到一的完整演进过程，最终所有功能集成于 `or_camera.html`。

---

## 🔧 技术栈详解

### 后端 (server.py)

| 技术 / 模式 | 说明 |
|------------|------|
| **Python asyncio** | 异步事件循环驱动 WebSocket 服务，单线程处理数千并发帧 |
| **websockets** | 轻量级 WebSocket 框架，支持异步迭代 `async for message in websocket` |
| **MediaPipe Hand Landmarker** | Google 提供的 21 点手部关键点模型，选用 `VIDEO` 模式利用帧间时序信息提升追踪稳定性（相比 IMAGE 模式逐帧独立推理更平滑） |
| **asyncio.to_thread** | 将 MediaPipe 同步 `detect_for_video()` 调用卸载到线程池，避免阻塞事件循环，确保帧接收不积压 |
| **NumPy** | `np.frombuffer` 零拷贝将 RGBA 字节流映射为数组，`np.ascontiguousarray` + 切片翻转 Y 轴，高效转换为 MediaPipe 所需 SRGB 格式 |
| **Base64 + OpenCV** | 兼容降级路径：当浏览器发来 Base64 JPEG 文本帧时，通过 `cv2.imdecode` 解码 |
| **os.getenv** | 模型路径通过环境变量 `MODEL_PATH` 配置，支持不同部署环境灵活切换 |

### 前端 (or_camera.html)

| 技术 / 模式 | 说明 |
|------------|------|
| **Three.js r128** | 核心 3D 引擎：`PerspectiveCamera`、`BufferGeometry`、`PointsMaterial`、`AdditiveBlending` 实现发光粒子 |
| **LineSegments2** | Three.js 扩展 — 支持变宽线条（`LineMaterial` + `LineGeometry`），渲染手部 21 点间 20 条骨架连线 |
| **WebGLRenderTarget** | GPU 端截取 `<video>` 当前帧，降采样至 ≤256px（保持宽高比），大幅降低 WebSocket 传输带宽（256×256×4 = 256KB/帧） |
| **OrthographicCamera** | 正交投影精确采样视频纹理到 RenderTarget，避免透视变形 |
| **Canvas 程序化纹理** | 使用 `createRadialGradient` 生成 64×64 柔光径向渐变精灵图，粒子无需外部贴图；爱心另有专用粉红色调渐变纹理 |
| **WebSocket 二进制协议** | 前端→后端：`[4B width(LE)][4B height(LE)][RGBA pixels]`，比 Base64 节省 ~33% 带宽；后端→前端：JSON |
| **状态机模式** | `IDLE → APPEAR → FAST → HEART → 爆炸 → 终幕` 六阶段清晰流转，`evaluateStateTransitions()` 每帧检查转移条件 |
| **Smoothstep 缓动** | `t²(3-2t)` 曲线 — 粒子汇聚前半段加速、后半段减速，动画更加自然流畅 |
| **爱心参数方程** | 2D 轮廓：`x=16sin³(t)`, `y=13cos(t)-5cos(2t)-2cos(3t)-cos(4t)`；3D 膨胀：`r=random^0.6` + Z 轴正弦分布，生成立体爱心点云 |
| **有机心跳波形** | 双重正弦叠加 — 主搏动 `sin⁴(t)` + 次搏动 `sin⁵(2t-π/2)`，随蓄力进度心率从 4.2Hz 加速到 19.2Hz |
| **爆炸物理** | 径向初速度 + 每帧 0.97 阻尼衰减 + 随机风场扰动 + 屏幕位置抖动（模拟冲击波），粒子颜色从亮白→暗红过渡 |
| **MeshPhysicalMaterial** | 终幕 3D 爱心模型：`metalness: 0.2`、`roughness: 0.1`、`clearcoat: 1.0` 实现类玻璃反射质感 |
| **FogExp2** | 终幕指数雾 `density: 0.0008`，远处爱心自然淡入深色背景，营造空间纵深感 |
| **Shape + ExtrudeGeometry** | `bezierCurveTo` 绘制爱心 2D 轮廓 → `ExtrudeGeometry` 挤出为立体模型，共享复用（所有 150 个爱心用同一 geometry） |
| **Sprite + CanvasTexture** | 终幕文字弹幕：Canvas 动态渲染文字 + 圆角矩形 + 阴影 → 贴到 Sprite，高效渲染大量飘浮文本 |
| **object-fit: cover 补偿** | CSS `object-fit: cover` 会裁剪视频边缘，通过 `coverCrop` 计算裁剪区域并反向映射手部坐标到可见区域 |
| **双素材共享几何** | `particleMaterial`（默认柔光）和 `heartMaterial`（粉色爱心）共享同一 `BufferGeometry` 的 15000 顶点，通过 opacity 切换显示 |

---

## 📡 通信协议

### 前端 → 后端（上行）

| 偏移 | 长度 | 内容 |
|------|------|------|
| 0 | 4 字节 | 图像宽度 (Little Endian) |
| 4 | 4 字节 | 图像高度 (Little Endian) |
| 8 | width × height × 4 | RGBA 像素数据（已降采样至 ≤256px） |

### 后端 → 前端（下行）

```json
{
  "hands": [[{ "x": 0.5, "y": 0.6, "z": -0.02 }, ...], ...],
  "handedness": [[{ "category_name": "Left", "score": 0.98 }], ...],
  "gesture": "ok" | "heart_half" | "none",
  "gesture_hand": "Left" | "Right" | null
}
```

---

## 🚀 快速开始

### 环境要求

- **Python** ≥ 3.8
- **浏览器** — 最新版 Chrome / Edge / Firefox（需支持 WebGL + WebSocket + `getUserMedia`）
- **摄像头** — 笔记本内置或外接 USB 摄像头均可

### 1. 下载模型文件

从 Google 官方下载 MediaPipe Hand Landmarker 模型：

```
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

也可使用以下命令：

```bash
curl -O https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

将下载的 `hand_landmarker.task` 放置到项目根目录。

### 2. 安装 Python 依赖

```bash
pip install websockets opencv-python numpy mediapipe
```

### 3. 配置模型路径（可选）

默认情况下，程序会自动查找 `server.py` 同级目录下的 `hand_landmarker.task`，无需额外配置。

如需将模型放在其他位置，可通过环境变量指定：

**Windows (PowerShell):**
```powershell
$env:MODEL_PATH = "你的路径\hand_landmarker.task"
```

**Linux / macOS:**
```bash
export MODEL_PATH="/你的路径/hand_landmarker.task"
```

### 4. 启动后端

```bash
python server.py
```

看到以下输出表示启动成功：

```
Python 手势识别服务已启动，正在监听 ws://localhost:8765 ...
```

### 5. 打开前端

用浏览器直接打开 `or_camera.html`（或使用 Live Server 等工具），允许摄像头权限即可开始体验。

---

## ✋ 手势说明

### OK 手势 👌

拇指尖与食指尖捏合，两指尖的 3D 欧氏距离 < 0.06（归一化坐标）时触发。

> **效果**：唤醒粒子系统，15000 颗光点开始布朗运动。

```
算法伪代码：
  dx = thumb_tip.x - index_tip.x
  dy = thumb_tip.y - index_tip.y
  dz = thumb_tip.z - index_tip.z
  distance = √(dx² + dy² + dz²)
  return distance < 0.06
```

### 半心手势 🫶

需要同时满足三个条件：

| 条件 | 判断逻辑 | 阈值 |
|------|---------|------|
| 拇指向下 | `thumb_tip.y > thumb_mcp.y` | — |
| 四指伸直 | 食指/中指/无名指/小指 的 `tip.y < mcp.y` | — |
| 四指并拢 | `max(x1,x2,x3,x4) - min(x1,x2,x3,x4)` | < 0.12 |

> **效果**：触发爱心汇聚动画，粒子从散落状态在 ~0.75s 内平滑汇聚成 3D 爱心形态。

---

## 🎮 状态机详解

```
                 OK 手势
    ┌──────┐  ───────────▶  ┌────────┐
    │ IDLE │                 │ APPEAR │
    │ 静止  │◀───────────────│  唤醒   │
    └──────┘   手部消失       └───┬────┘
                                 │
                   普通手部出现    │    半心手势
                                 ▼         │
                            ┌────────┐     │
                            │  FAST  │     │
                            │  加速   │◀────┘
                            └───┬────┘  半心消失/手部消失
                                │
                          半心手势│
                                ▼
                    ┌──────────────────────────┐
                    │          HEART            │
                    │  汇聚(0.75s) → 静止(0.5s)  │
                    │  → 纯心跳(2s) → 蓄力(3s)   │
                    │  → 爆炸                    │
                    └──────────┬───────────────┘
                               │ 爆炸完成
                               ▼
                    ┌──────────────────────────┐
                    │         FINAL            │
                    │  3D 爱心雨 + 文字弹幕     │
                    └──────────────────────────┘
```

### 各阶段粒子行为

| 阶段 | 持续 | 粒子表现 | 摄像机透明度 | 粒子材质 |
|------|------|---------|:----------:|---------|
| **IDLE** | — | 不可见 (opacity=0) | 100% | 柔光 |
| **APPEAR** | — | 布朗运动低速 (0.15/帧) | 70% | 柔光 |
| **FAST** | — | 布朗运动高速 (0.45/帧) + 绕轴旋转 | 70% | 柔光 |
| **HEART·汇聚** | ~0.75s | Smoothstep 插值 → 爱心目标位置 | 100% → 65% | 柔光→爱心 |
| **HEART·静止** | 0.5s | 爱心形态 + 颜色距心流光 | 100%→65% | 爱心 |
| **HEART·心跳** | 2s | 双重正弦心跳 + 呼吸缩放 | 65% | 爱心 |
| **HEART·蓄力** | 3s | 心率加速 4.2→19.2Hz + 膨胀 3.5× + 屏幕归中 | 65%→0% | 爱心 |
| **爆炸** | ~1s | 径向扩散 + 阻尼衰减 + 风场 + 颜色变暗 | 0% | 爱心→柔光 |
| **终幕** | ∞ | 150 颗 3D 爱心 + 30 条弹幕循环飘浮 | — | 全新场景 |

---

## ⚙️ 配置项

### 后端 (server.py)

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MODEL_PATH` | `hand_landmarker.task` 绝对路径 | 模型文件路径（环境变量） |
| `HOST` | `localhost` | WebSocket 绑定地址 |
| `PORT` | `8765` | WebSocket 监听端口 |
| `num_hands` | `2` | 同时检测的最大手数 |

### 前端 (or_camera.html)

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `PARTICLE_BASE_SPEED` | `0.15` | APPEAR 状态粒子速度 |
| `PARTICLE_FAST_SPEED` | `0.45` | FAST 状态粒子速度 |
| `MORPH_SPEED` | `0.022` | 汇聚动画速率 |
| `SCATTER_SPEED` | `0.06` | 散开动画速率 |
| `particleCount` | `15000` | 粒子总数 |
| `SEND_INTERVAL` | `16` | 帧发送间隔 (ms, ≈60fps) |
| `PARTICLE_SPREAD_XY` | `350` | 粒子初始 XY 散布范围 |
| `PARTICLE_SPREAD_Z` | `300` | 粒子初始 Z 散布范围 |

---

## ❓ 常见问题

<details>
<summary><b>启动 server.py 报错：找不到 hand_landmarker.task</b></summary>

检查 `MODEL_PATH` 环境变量，或修改 `server.py` 第 14 行的默认路径为模型文件的**绝对路径**。

```python
MODEL_PATH = os.getenv('MODEL_PATH', r'你的绝对路径\hand_landmarker.task')
```
</details>

<details>
<summary><b>网页打开后无反应 / 控制台报 WebSocket 错误</b></summary>

1. 确认后端已启动：`python server.py` 应在终端打印 "Python 手势识别服务已启动"
2. 确认端口 8765 未被占用
3. 如果使用 HTTPS 访问页面，需将 `ws://` 改为 `wss://` 并配置 SSL
</details>

<details>
<summary><b>页面空白 / 粒子不显示</b></summary>

1. 浏览器必须支持 WebGL — 访问 `chrome://gpu` 或 `about:support` 检查
2. 检查浏览器控制台是否有 Three.js CDN 加载失败的错误
3. 部分浏览器限制 `file://` 协议下访问摄像头，建议使用本地服务器（如 VS Code Live Server 插件）
</details>

<details>
<summary><b>摄像头打不开</b></summary>

1. 浏览器需要 HTTPS 或 `localhost` 才能使用 `getUserMedia`
2. 检查系统隐私设置中是否允许浏览器访问摄像头
3. Windows 用户可在 设置 → 隐私 → 相机 中开启权限
</details>

<details>
<summary><b>手势识别不准确</b></summary>

1. 保证光线充足，手掌在画面中清晰可见
2. 半心手势需要四指**完全并拢**且**伸直**，拇指**明显向下**
3. OK 手势需要拇食指指尖捏合，距离阈值可在 `detect_ok()` 中调整（改大容错率更高）
</details>

---

## 🗺️ 项目演进路线

```
lizi.html ──▶ liziV2.html ──▶ 2hearclam.html ──▶ 2hearbaozhaV1 ──▶ 2hearbaozhaV2 ──▶ or_camera.html
 基础粒子       +布朗运动        +爱心颜色流光       +心跳爆炸v1     +蓄力+增强爆炸    ★ 最终集成版

2hear.html ──▶ loveV3.html ──────────────────────────────────────────────────────────────▶ or_camera.html
 基础爱心       终幕3D爱心雨                                                                  (终幕集成)
```

整个项目经历了 7 个原型的迭代，从单纯的粒子效果验证，到爱心形态生成，再到心跳动画、爆炸特效、终幕场景，最终将所有功能集成到 `or_camera.html` 并结合 `server.py` 实现手势驱动的实时交互。

---

## 📄 许可证

MIT License — 详见 [LICENSE](LICENSE) 文件。

---

<div align="center">

**用指尖捏出一个世界** ✨

</div>
