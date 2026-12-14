
88

把排查 OOM 当成「医生看病」：先做全身体检分科室，再做专项检查，绝不一上来就瞎猜代码。下面是一套**完全通用、任何前端/桌面端都能套用**的 4 阶段 DevTools 排查 SOP。

---

### 阶段 0：体检前准备（避坑必做）

1. **开无痕窗口 / 关掉插件**：防止浏览器插件自己漏内存误导你。
2. **固定复现动作**：比如「操作 A 重复 5 次」或「静置挂机 3 分钟」。
3. **养成习惯：看数据前先点 GC**：在 DevTools → **Memory 面板**左上角点垃圾桶图标（手动垃圾回收），把正常的临时垃圾清掉，**清不掉还越涨越高的才是真泄漏**。

---

### 阶段 1：全局分锅（30 秒确定走哪条路）

同时打开两个总控仪表盘：

- **Chrome 任务管理器**（快捷键 `Shift + Esc`，右键表头勾上：`内存占用`、`JavaScript 使用的内存`、`GPU 内存`、`图像缓存`）。
- **DevTools → Performance Monitor**（按 `Cmd/Ctrl + Shift + P` 搜 `Show Performance monitor`，盯住 `JS heap size`、`DOM Nodes`、`JS event listeners`）。

做完一轮复现操作并点 GC 后，对照下表分流：

| 看到的现象 | 病根分类 | 下一步去哪 |
| --- | --- | --- |
| **JS 内存**和总内存一起狂涨，点 GC 降不回起点 | **A. JS 堆泄漏**（闭包/缓存/全局数组/未解绑） | → 去 **阶段 2A** |
| **JS 内存**稳如泰山，但**总内存**狂涨 | **B. 原生内存 / GPU 泄漏**（C++ 底层/显卡黑账） | → 去 **阶段 2B** |
| 平时没事，点某个按钮**瞬间暴涨直接白屏崩溃** | **C. 瞬时峰值 OOM**（死循环/超大对象/瞬间解码） | → 去 **阶段 2C** |

---

### 阶段 2A：查 JS 堆泄漏（三快照对比法，最准）

不要只拍 1 张快照（里面全是正常代码，根本看不出谁漏了），用标准的 **3 快照法**：

1. 页面刚进稳态 → 点垃圾桶 GC → 拍 **Snapshot 1**（基线）。
2. 做 1 轮疑似泄漏操作（如打开再关掉弹窗、切一次页面）→ 点 GC → 拍 **Snapshot 2**。
3. **再做 1 轮同样操作** → 点 GC → 拍 **Snapshot 3**。
4. 点开 **Snapshot 3**，把顶部下拉框从 `Summary` 改成：**`Objects allocated between Snapshot 1 and Snapshot 2`**。
   - *大白话*：意思是「在第 1~2 步之间生出来、但到第 3 步还没死的对象」，一次性过滤掉 99% 的噪音！

**怎么从快照里揪出代码行**：

1. 按 **`Retained Size`（保留大小：删掉它能省多少内存）** 从大到小排序。
2. 点排最前面的可疑对象，看下方 **`Retainers`（引用链：谁死死拽着它不放手）**。
3. 顺着 `Retainers` 往下展开，找到你认识的业务函数/Store/事件监听，点右侧文件名直接跳到源码行。
4. **快捷排查**：在快照搜索框直接搜 `Detached`（页面删了但内存没放的 DOM 树）。

> **备选工具**：Memory 面板的 **`Allocation instrumentation on timeline`**。录屏过程中看时间轴：**灰色柱子** = 已回收的正常内存，**一直亮蓝色的柱子** = 泄漏内存，框选蓝色柱子就能直接看是谁创建的。

---

### 阶段 2B：查原生内存 / GPU 泄漏（JS 堆看不到的黑账）

JS 堆快照管不到 C++ 和显卡内存，必须靠**拆账**缩小范围：

#### 第 1 步：用 `chrome://tracing` 透视底层分配器（最硬核）

1. 地址栏输入 `chrome://tracing` → 点 **Record** → 点 **Edit categories** → 勾上 **`disabled-by-default-memory-infra`** → 录 5~10 秒后点 Stop。
2. 点击时间轴上方的紫色圆点 **`M`（Memory Dump）**，就能看到浏览器每个底层部门各吃了多少 MB：

| 哪个部门暴涨 | 代表什么 | 对应检查工具 |
| --- | --- | --- |
| **`gpu` / `skia` / `cc`** | 显存、合成层、图片位图、Canvas/WebGL 纹理 | DevTools **Layers 面板**（看层数与显存）、检查大图尺寸/WebGL `dispose()`/`ImageBitmap.close()` |
| **`blob`** | 未释放的 `Blob` / `ObjectURL` | 地址栏直接开 **`chrome://blob-internals/`** 看残留列表 |
| **`blink_gc` / `dom`** | C++ 侧 DOM 树、`<iframe>`、`<video>` | 看 Performance Monitor 的 `DOM Nodes` 曲线 + 快照搜 `Detached` |
| **`partition_alloc` / `malloc`** | C++ 通用堆（跨进程消息、超大字符串、事件队列、Worker、WASM） | 检查跨 Tab 广播（`StorageEvent`/`BroadcastChannel`）、`postMessage`、未 `terminate()` 的 Worker |

#### 第 2 步：锁定可疑方向后，用「两板斧」抓具体代码

1. **Console 劫持抓调用栈**：给怀疑的高频 API 包一层 `console.trace`，谁在狂调直接现形（如 `URL.createObjectURL`、`Storage.prototype.setItem`、`EventTarget.prototype.addEventListener`、`window.postMessage`）。
2. **二分屏蔽法**：把怀疑的模块/定时器/订阅关掉一半，重跑复现动作看任务管理器曲线平不平，3~4 轮就能把范围缩到具体几十行代码。

---

### 阶段 2C：查瞬时峰值 OOM（还没拍快照就崩了）

1. 打开 **DevTools → Performance**，勾选顶部的 **`Memory`** 复选框，点击录制。
2. 触发操作，在崩溃前点停止（如果太快就崩，改用 **Memory → Allocation sampling**，它对性能几乎零损耗）。
3. 找到 Memory 蓝色折线**垂直飙升**的那一毫秒，垂直往下看火焰图里正在执行的函数，就是瞬间造出巨型对象的凶手。

---

### 阶段 3：验收铁律（看曲线形状）

修完后，用**同一套复现动作连续做 5~10 轮**，每轮结束点一次 GC，看内存曲线：

- **合格（锯齿水平线）**：`升 → GC 掉回起点 → 升 → GC 掉回起点`。
- **不合格（楼梯递增线）**：每次 GC 后底线都比上次高一截 → 还有残余泄漏，回到阶段 1 继续查。
