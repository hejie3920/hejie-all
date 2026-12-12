function limitLoad(urls, handler, limit) {
    const sequence = [].concat(urls);
    let promises = [];
    promises = sequence.splice(0, limit).map((url, index) => {
        return handler(url).then(() => {
            return index;
        });
    });
    let p = Promise.race(promises);
    // <!-- sequence经过splice后会剔除掉已经请求的数据 -->
    // <!-- 然后下面的操作是把promise串起来串成一个promise串 -->
    for (let i = 0; i < sequence.length; i++) {
        p = p.then((res) => {
            promises[res] = handler(sequence[i]).then(() => {
                return res;
            });
            return Promise.race(promises);
        });
    }
}

/**
 * @param {*} urls 图片url数组
 * @param {*} handler 处理函数
 * @param {*} limit 同时执行的最大个数
 */
function limitLoad(urls, handler, limit) {}
function loadImg(url) {
    return new Promise((resolve, reject) => {
        let time = Math.random() * 1000;
        setTimeout(() => {
            console.warn(`${url}加载完成`);
            resolve(`${url}加载完成`);
        }, time);
    });
}

let dataList = new Array(19).fill(0).map((d, i) => i);
limitLoad(dataList, loadImg, 3);


## 来自你的消息:
请给我一个最现代化的方案，我现在要新建一个UI组件仓库，类似Antdesign，一般就是左侧是个Agent的聊天组件，右边就是各种和agent聊天中生成的资产类型相对应的组件，基础入参都是value和onChange，资产组件要支持treeShaking，按需引入，可以很方便其他仓库直接只使用这个资产组件，同时这个库还要有一个核心的组件JSONRenderer, 这个组件可以接收一个JSON，用户有了这个组件后，可以不用搭建页面，全靠json声明式就可以调动各种组件然后自动搭建一个页面，但是要注意的是，这种自动低代码的渲染模式下，资产组件的数据源全都来自socket，socket不断推资产过来时，agent聊天框里面流水输出，同时右侧的资产组件也要实时刷，请你给我设计这整个架构，先不用给具体的代码，需要考虑组件的主题之类，也要用Monorepo管理


## 来自 BrainMaker 的消息:
# AI Workbench 组件库 — 完整架构设计

---

## 一、Monorepo 整体结构

```
ai-workbench/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── release.yml
│       └── chromatic.yml              # Storybook 视觉回归测试
│
├── packages/
│   │
│   │  ===================== 基础层 =====================
│   │
│   ├── theme/                         # @ai-workbench/theme
│   │   ├── src/
│   │   │   ├── tokens/
│   │   │   │   ├── colors.ts          # 设计令牌: 颜色
│   │   │   │   ├── typography.ts      # 设计令牌: 字体
│   │   │   │   ├── spacing.ts         # 设计令牌: 间距
│   │   │   │   ├── shadows.ts
│   │   │   │   ├── radii.ts
│   │   │   │   ├── motion.ts          # 动画时长/缓动
│   │   │   │   └── index.ts
│   │   │   ├── presets/
│   │   │   │   ├── light.ts           # 亮色主题预设
│   │   │   │   ├── dark.ts            # 暗色主题预设
│   │   │   │   └── index.ts
│   │   │   ├── ThemeProvider.tsx       # React Context Provider
│   │   │   ├── useTheme.ts            # 消费主题的 hook
│   │   │   ├── createTheme.ts         # 用户自定义主题的工厂函数
│   │   │   ├── contract.css.ts        # vanilla-extract 主题契约
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── shared/                        # @ai-workbench/shared
│   │   ├── src/
│   │   │   ├── types/
│   │   │   │   ├── asset.ts           # 资产通用类型定义
│   │   │   │   ├── component.ts       # 组件契约类型
│   │   │   │   ├── socket.ts          # Socket 消息协议类型
│   │   │   │   ├── json-schema.ts     # JSONRenderer 的 Schema 类型
│   │   │   │   └── index.ts
│   │   │   ├── utils/
│   │   │   │   ├── json-path.ts       # 轻量 JSONPath 提取
│   │   │   │   ├── deep-merge.ts
│   │   │   │   ├── event-emitter.ts   # 类型安全的事件发射器
│   │   │   │   └── index.ts
│   │   │   ├── constants/
│   │   │   │   ├── asset-types.ts     # 资产类型枚举
│   │   │   │   ├── socket-events.ts   # Socket 事件名常量
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   │  ===================== 核心层 =====================
│   │
│   ├── socket-manager/                # @ai-workbench/socket-manager
│   │   ├── src/
│   │   │   ├── SocketManager.ts       # 核心: 连接管理/重连/心跳
│   │   │   ├── SocketProvider.tsx      # React Context
│   │   │   ├── useSocket.ts           # 基础 hook
│   │   │   ├── useAssetStream.ts      # 订阅某个资产 ID 的实时数据流
│   │   │   ├── useAgentStream.ts      # 订阅 Agent 聊天流
│   │   │   ├── middleware/
│   │   │   │   ├── types.ts           # 中间件类型
│   │   │   │   ├── logger.ts          # 日志中间件
│   │   │   │   ├── retry.ts           # 重试中间件
│   │   │   │   └── index.ts
│   │   │   ├── codec/
│   │   │   │   ├── json-codec.ts      # JSON 编解码
│   │   │   │   ├── msgpack-codec.ts   # MessagePack (可选高性能)
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── registry/                      # @ai-workbench/registry
│   │   ├── src/
│   │   │   ├── ComponentRegistry.ts   # 组件注册表 (单例)
│   │   │   ├── RegistryProvider.tsx    # React Context
│   │   │   ├── useRegistry.ts
│   │   │   ├── built-in.ts            # 内置组件的注册映射
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   │  ===================== 资产组件层 =====================
│   │
│   ├── assets/                        # @ai-workbench/assets
│   │   ├── src/
│   │   │   ├── DataTable/
│   │   │   │   ├── DataTable.tsx
│   │   │   │   ├── DataTable.styles.ts
│   │   │   │   ├── DataTable.types.ts
│   │   │   │   ├── DataTable.stories.tsx
│   │   │   │   ├── DataTable.test.tsx
│   │   │   │   └── index.ts           # 单独导出, 支持 tree-shaking
│   │   │   ├── Chart/
│   │   │   │   ├── Chart.tsx
│   │   │   │   ├── Chart.styles.ts
│   │   │   │   ├── Chart.types.ts
│   │   │   │   ├── presets/
│   │   │   │   │   ├── LineChart.tsx
│   │   │   │   │   ├── BarChart.tsx
│   │   │   │   │   ├── PieChart.tsx
│   │   │   │   │   └── index.ts
│   │   │   │   └── index.ts
│   │   │   ├── CodeBlock/
│   │   │   │   ├── CodeBlock.tsx
│   │   │   │   ├── CodeBlock.types.ts
│   │   │   │   └── index.ts
│   │   │   ├── Markdown/
│   │   │   │   ├── Markdown.tsx
│   │   │   │   ├── Markdown.types.ts
│   │   │   │   └── index.ts
│   │   │   ├── JSONViewer/
│   │   │   │   └── ...
│   │   │   ├── ImageGallery/
│   │   │   │   └── ...
│   │   │   ├── Terminal/
│   │   │   │   └── ...
│   │   │   ├── FileTree/
│   │   │   │   └── ...
│   │   │   ├── LogViewer/
│   │   │   │   └── ...
│   │   │   ├── FormPanel/
│   │   │   │   └── ...
│   │   │   ├── MindMap/
│   │   │   │   └── ...
│   │   │   ├── Diff/
│   │   │   │   └── ...
│   │   │   ├── AudioPlayer/
│   │   │   │   └── ...
│   │   │   ├── VideoPlayer/
│   │   │   │   └── ...
│   │   │   ├── Sandbox/                # iframe 沙箱, 渲染 HTML/React
│   │   │   │   └── ...
│   │   │   │
│   │   │   │  -- 每个组件都是 (value, onChange) 契约 --
│   │   │   │
│   │   │   └── index.ts               # 统一入口 (barrel export)
│   │   ├── package.json               # sideEffects: false
│   │   └── tsconfig.json
│   │
│   │  ===================== Agent 聊天层 =====================
│   │
│   ├── agent-chat/                    # @ai-workbench/agent-chat
│   │   ├── src/
│   │   │   ├── AgentChat.tsx          # 主聊天组件
│   │   │   ├── AgentChat.types.ts
│   │   │   ├── MessageBubble/
│   │   │   │   ├── UserBubble.tsx
│   │   │   │   ├── AgentBubble.tsx
│   │   │   │   ├── AssetRefBubble.tsx # 消息中引用资产的卡片
│   │   │   │   └── StreamingBubble.tsx# 流式输出气泡
│   │   │   ├── InputBar/
│   │   │   │   ├── InputBar.tsx
│   │   │   │   ├── AttachmentPicker.tsx
│   │   │   │   └── index.ts
│   │   │   ├── hooks/
│   │   │   │   ├── useAgentChat.ts    # 聊天状态管理
│   │   │   │   ├── useStreamParser.ts # 解析 SSE / WS 流式文本
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   │  ===================== JSON 渲染器层 =====================
│   │
│   ├── json-renderer/                 # @ai-workbench/json-renderer
│   │   ├── src/
│   │   │   ├── JSONRenderer.tsx       # 核心: 声明式 JSON → 页面
│   │   │   ├── JSONRenderer.types.ts
│   │   │   ├── LayoutEngine/
│   │   │   │   ├── GridLayout.tsx
│   │   │   │   ├── FlexLayout.tsx
│   │   │   │   ├── SplitLayout.tsx    # 左右分栏 (chat | assets)
│   │   │   │   ├── TabsLayout.tsx
│   │   │   │   ├── FreeLayout.tsx     # 自由拖拽
│   │   │   │   └── index.ts
│   │   │   ├── SlotResolver.tsx       # 解析 JSON 中的组件槽位
│   │   │   ├── DataBinder.tsx         # 将 socket 数据绑定到组件
│   │   │   ├── hooks/
│   │   │   │   ├── useJSONSchema.ts
│   │   │   │   ├── useSlotData.ts
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   │  ===================== 一体化「开箱即用」层 ===============
│   │
│   ├── workbench/                     # @ai-workbench/workbench
│   │   ├── src/
│   │   │   ├── Workbench.tsx          # 开箱即用: 整合所有包的顶层组件
│   │   │   ├── Workbench.types.ts
│   │   │   ├── presets/
│   │   │   │   ├── code-review.json   # 预设配置
│   │   │   │   ├── data-analysis.json
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   │  ===================== CLI 工具 =========================
│   │
│   └── cli/                           # @ai-workbench/cli
│       ├── src/
│       │   ├── commands/
│       │   │   ├── init.ts            # 初始化项目
│       │   │   ├── add-asset.ts       # 脚手架生成新资产组件
│       │   │   └── gen-schema.ts      # 从 TS 类型生成 JSON Schema
│       │   └── index.ts
│       ├── templates/
│       │   └── asset-component/       # 资产组件模板
│       └── package.json
│
├── apps/
│   ├── docs/                          # 文档站 (VitePress / Nextra)
│   │   ├── pages/
│   │   │   ├── guide/
│   │   │   │   ├── getting-started.mdx
│   │   │   │   ├── theming.mdx
│   │   │   │   ├── custom-assets.mdx
│   │   │   │   └── json-renderer.mdx
│   │   │   ├── components/            # 每个组件的文档
│   │   │   └── api/
│   │   └── package.json
│   │
│   ├── storybook/                     # Storybook 组件开发/演示
│   │   ├── .storybook/
│   │   │   ├── main.ts
│   │   │   ├── preview.ts
│   │   │   └── theme.ts
│   │   └── package.json
│   │
│   └── playground/                    # 在线 Playground
│       ├── src/
│       │   ├── App.tsx                # 左边 JSON 编辑器, 右边实时预览
│       │   └── mock-socket.ts         # 模拟 WebSocket 数据
│       └── package.json
│
├── tooling/
│   ├── eslint-config/                 # 共享 ESLint 配置
│   ├── tsconfig/                      # 共享 TS 配置
│   ├── vitest-config/                 # 共享测试配置
│   └── build-config/                  # 共享构建配置 (tsup / rollup)
│
├── turbo.json                         # Turborepo 配置
├── pnpm-workspace.yaml
├── package.json
├── .changeset/                        # Changesets 版本管理
│   └── config.json
└── README.md
```

---

## hejie1 二、包依赖关系图

```
                    ┌──────────┐
                    │  shared  │  ← 零依赖, 纯类型+工具
                    └────┬─────┘
                         │
                    ┌────┴─────┐
                    │  theme   │  ← 依赖 shared (使用类型)
                    └────┬─────┘
                         │
           ┌─────────────┼─────────────┐
           │             │             │
    ┌──────┴───┐  ┌──────┴────┐  ┌─────┴──────┐
    │ socket-  │  │ registry  │  │   assets   │
    │ manager  │  │           │  │            │
    └──────┬───┘  └──────┬────┘  └─────┬──────┘
           │             │             │
           │        ┌────┴─────┐       │
           │        │  agent-  │       │
           │        │  chat    │───────┘  (引用 AssetRefBubble)
           │        └────┬─────┘
           │             │
           └──────┬──────┘
                  │
          ┌───────┴────────┐
          │ json-renderer  │  ← 组合: socket + registry + assets
          └───────┬────────┘
                  │
          ┌───────┴────────┐
          │   workbench    │  ← 顶层封装, 开箱即用
          └────────────────┘

依赖原则:
- shared 和 theme 被所有包依赖
- assets 不依赖 socket-manager (纯 UI, value/onChange)
- socket-manager 不依赖 assets (纯数据)
- json-renderer 是「胶水层」, 把 socket 数据绑定到 assets
- workbench 是「便利层」, 不想自己组装的用户直接用这个
```

---

## 三、核心设计详解

### 3.1 资产组件契约 — `value` / `onChange` 范式

```
每个资产组件的 Props 必须遵循:

┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  interface AssetComponentProps<V> {                          │
│    // ========= 数据契约 (必选) =========                     │
│    value: V;                   // 组件要渲染的数据             │
│    onChange?: (value: V) => void;  // 数据变化回调             │
│                                                             │
│    // ========= 通用可选 =========                            │
│    loading?: boolean;          // 是否加载中                  │
│    error?: Error | null;       // 错误状态                    │
│    className?: string;                                      │
│    style?: React.CSSProperties;                             │
│    theme?: 'light' | 'dark' | ThemeOverride;                │
│                                                             │
│    // ========= 资产元信息 (JSONRenderer 注入) =========      │
│    assetMeta?: {                                            │
│      id: string;               // 资产实例 ID                │
│      type: string;             // 资产类型                   │
│      title?: string;                                        │
│    };                                                       │
│                                                             │
│    // ========= 与 Agent 通信 (可选) =========                │
│    onSendToAgent?: (payload: SendToAgentPayload) => void;   │
│  }                                                          │
│                                                             │
│  好处:                                                       │
│  1. 任何人 import { DataTable } from '@ai-workbench/assets' │
│     直接传 value + onChange 就能用, 完全脱离 socket           │
│  2. JSONRenderer 模式下, DataBinder 负责把 socket 数据        │
│     映射成 value, 把 onChange 映射成 socket 发送              │
│  3. 和 Ant Design 的 Form 体系完全兼容                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Tree-Shaking 保障策略

```
保障 tree-shaking 的 5 个关键点:

1. package.json 配置
   {
     "sideEffects": false,           ← 标记无副作用
     "module": "dist/esm/index.js",  ← ESM 入口
     "exports": {
       ".": {
         "import": "./dist/esm/index.js",
         "require": "./dist/cjs/index.js",
         "types": "./dist/types/index.d.ts"
       },
       // 每个组件都有独立入口 ↓
       "./DataTable": {
         "import": "./dist/esm/DataTable/index.js",
         "types": "./dist/types/DataTable/index.d.ts"
       },
       "./Chart": {
         "import": "./dist/esm/Chart/index.js",
         "types": "./dist/types/Chart/index.d.ts"
       },
       ...
     }
   }

2. Barrel Export 只做 re-export, 不做逻辑
   // assets/src/index.ts
   export { DataTable } from './DataTable';
   export { Chart } from './Chart';
   export { CodeBlock } from './CodeBlock';
   // 纯 re-export, bundler 可以静态分析

3. 构建工具选择 tsup (基于 esbuild)
   - 输出 ESM + CJS 双格式
   - 保留 ES module 结构
   - 每个组件一个 chunk

4. 样式方案选择 vanilla-extract 或 CSS Modules
   - 编译时生成, 不注入运行时 CSS-in-JS
   - 不用的组件样式不会被打包进去

5. 用户侧两种引入方式都支持:
   // 方式 A: 全量引入 (tree-shaking 生效)
   import { DataTable, Chart } from '@ai-workbench/assets';

   // 方式 B: 路径引入 (100% 确保不引入其他组件)
   import { DataTable } from '@ai-workbench/assets/DataTable';
```

### 3.3 主题系统设计

```
三层主题架构:

┌─────────────────────────────────────────────────────┐
│               第一层: Design Tokens                  │
│                                                     │
│  语义化变量, 与具体组件无关                            │
│                                                     │
│  colorBgPrimary                                     │
│  colorTextPrimary                                   │
│  colorBorder                                        │
│  fontSizeBase                                       │
│  radiusMd                                           │
│  spacingMd                                          │
│  shadowCard                                         │
│  motionDurationFast                                 │
│  ...                                                │
│                                                     │
├─────────────────────────────────────────────────────┤
│               第二层: Component Tokens               │
│                                                     │
│  从 Design Tokens 派生, 针对某类组件                  │
│                                                     │
│  dataTableHeaderBg     → defaults to colorBgPrimary │
│  chartGridColor        → defaults to colorBorder    │
│  codeBlockBg           → defaults to colorBgElevated│
│  agentChatBubbleRadius → defaults to radiusMd       │
│  ...                                                │
│                                                     │
├─────────────────────────────────────────────────────┤
│               第三层: Instance Override              │
│                                                     │
│  JSON 配置中每个资产实例可以覆盖                      │
│                                                     │
│  { "id": "my-table", "type": "DataTable",           │
│    "themeOverride": { "headerBg": "#1a1a2e" } }     │
│                                                     │
└─────────────────────────────────────────────────────┘

实现方式: CSS 变量 + vanilla-extract 主题契约

  <ThemeProvider theme={darkTheme}>
    <Workbench ... />
  </ThemeProvider>

  createTheme() 工厂函数让用户自定义:

  const myTheme = createTheme({
    extends: 'dark',
    tokens: {
      colorBgPrimary: '#0a0a0f',
      colorAccent: '#7c3aed',
    },
    components: {
      DataTable: { headerBg: '#111122' },
      AgentChat: { bubbleRadius: '16px' },
    },
  });
```

### 3.4 Socket Manager 设计

```
职责边界:

SocketManager 只负责:
  1. WebSocket 连接生命周期 (连接/断开/重连/心跳)
  2. 消息编解码 (JSON / MsgPack)
  3. 消息路由 (根据消息 type 分发到不同 subscriber)
  4. 中间件管道 (日志/重试/鉴权/压缩)

SocketManager 不负责:
  ✗ 知道什么是「资产」
  ✗ 知道什么是「Agent」
  ✗ 知道 UI 长什么样

消息协议 (统一信封格式):

  interface SocketMessage {
    type: string;              // 消息类型
    topic?: string;            // 订阅主题 (可选)
    payload: unknown;          // 业务数据
    meta?: {
      timestamp: number;
      seq?: number;            // 序列号, 用于排序
      assetId?: string;        // 关联的资产 ID
      correlationId?: string;  // 请求-响应关联
    };
  }

  常见 type 值:
  - "agent:token"       → Agent 流式输出的一个 token
  - "agent:done"        → Agent 一轮回复结束
  - "asset:create"      → 新建一个资产
  - "asset:update"      → 更新一个资产的 value
  - "asset:patch"       → 增量更新 (JSON Patch)
  - "asset:delete"      → 删除一个资产
  - "asset:snapshot"    → 全量快照 (用于初始化 / 重连恢复)

React 集成:

  <SocketProvider url="wss://..." options={...}>
    <App />
  </SocketProvider>

  // 在任何地方订阅
  const data = useAssetStream('asset-123');
  // data 会随着 socket 推送实时更新
```

### 3.5 Registry 组件注册 — 让 JSONRenderer 能找到组件

```
注册表设计:

  ComponentRegistry = Map<string, RegisteredComponent>

  interface RegisteredComponent {
    component: React.ComponentType<AssetComponentProps<any>>;
    meta: {
      type: string;            // 'DataTable', 'Chart', ...
      displayName: string;
      description?: string;
      icon?: string;
      defaultValue: unknown;   // value 的默认值
      valueSchema?: JSONSchema;// value 的 JSON Schema (可选, 用于校验)
    };
  }

注册方式:

  方式 1: 内置组件自动注册
  import { registerBuiltInAssets } from '@ai-workbench/registry';
  registerBuiltInAssets(); // 注册所有内置资产组件

  方式 2: 应用层注册自定义组件
  import { registry } from '@ai-workbench/registry';
  import { MyCustomChart } from './MyCustomChart';

  registry.register('MyCustomChart', {
    component: MyCustomChart,
    meta: {
      type: 'MyCustomChart',
      displayName: '自定义图表',
      defaultValue: { series: [] },
    },
  });

  方式 3: JSON 配置中使用
  {
    "assets": [
      { "type": "DataTable", ... },     // 内置
      { "type": "MyCustomChart", ... }, // 自定义, 只要注册了就能用
    ]
  }

核心原则: JSONRenderer 通过 type 字符串去 Registry 查找组件,
找到就渲染, 找不到就渲染 fallback (错误提示或空态)
```

### 3.6 JSONRenderer — 声明式渲染引擎

```
JSONRenderer 是整个系统的核心枢纽, 它做三件事:

  1. 解析 JSON Schema → 生成布局
  2. 从 SocketManager 获取数据 → 绑定到组件的 value
  3. 从 Registry 查找组件 → 渲染到布局槽位中

数据流:

  ┌──────────┐     message      ┌───────────┐    value     ┌───────────┐
  │  Socket  │ ──────────────►  │  Data     │ ──────────► │  Asset    │
  │  Server  │                  │  Binder   │              │  Component│
  └──────────┘                  └───────────┘              └─────┬─────┘
                                                                │
                                                           onChange
                                                                │
                                                                ▼
                                                        ┌──────────────┐
                                                        │ onSendToAgent│
                                                        │ (可选, 发回   │
                                                        │  Agent Chat) │
                                                        └──────────────┘

DataBinder 的核心逻辑:

  - 监听 socket 消息
  - 当收到 type === "asset:update" && assetId === 当前组件的 id
  - 从 payload 中提取数据 (可以用 dataMapping 做 JSONPath 映射)
  - 将提取的数据设置为组件的 value
  - 如果是 "asset:patch", 则用 JSON Patch (RFC 6902) 增量更新

增量更新策略 (关键性能优化):

  策略 1: 全量替换 (简单, 适用小数据)
    asset:update → 直接替换 value

  策略 2: JSON Patch (高效, 适用大数据)
    asset:patch → 
    { "op": "replace", "path": "/rows/3/status", "value": "done" }
    只更新变化的部分, 配合 Immer 保持不可变性

  策略 3: 追加模式 (适用流式日志等)
    asset:append → value.logs.push(newLine)
    不替换, 只追加

  这三种策略在 JSON 配置中可以声明:
    { "updateStrategy": "patch" }   // 默认 "replace"
```

### 3.7 JSON Schema 完整结构

```
{
  "version": "1.0",
  "id": "workspace-xxx",
  "title": "代码审查

## 来自你的消息:
继续，完整结构是怎样的


## 来自 BrainMaker 的消息:
# AI Workbench 组件库 — 完整架构设计（续）

## 一、完整 Monorepo 目录结构

```
ai-workbench/
├── .github/
│   └── workflows/
│       ├── ci.yml                     # lint + test + build
│       ├── release.yml                # changeset publish
│       └── chromatic.yml              # Storybook 视觉回归
│
├── .changeset/                        # changeset 版本管理
│   └── config.json
│
├── .husky/                            # Git hooks
│   ├── pre-commit                     # lint-staged
│   └── commit-msg                     # commitlint
│
├── packages/
│   │
│   │  ===================== 基础层 =====================
│   │
│   ├── theme/                         # @ai-workbench/theme
│   │   ├── src/
│   │   │   ├── tokens/
│   │   │   │   ├── colors.ts
│   │   │   │   ├── typography.ts
│   │   │   │   ├── spacing.ts
│   │   │   │   ├── shadows.ts
│   │   │   │   ├── radii.ts
│   │   │   │   ├── motion.ts
│   │   │   │   ├── z-index.ts
│   │   │   │   └── index.ts
│   │   │   ├── presets/
│   │   │   │   ├── light.ts
│   │   │   │   ├── dark.ts
│   │   │   │   └── index.ts
│   │   │   ├── ThemeProvider.tsx
│   │   │   ├── useTheme.ts
│   │   │   ├── createTheme.ts
│   │   │   ├── styled.ts              # 工具函数: CSS变量注入
│   │   │   ├── media.ts               # 响应式断点
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   ├── shared/                        # @ai-workbench/shared
│   │   ├── src/
│   │   │   ├── types/
│   │   │   │   ├── asset.ts           # Asset 通用类型
│   │   │   │   ├── component.ts       # 组件 Props 契约
│   │   │   │   ├── socket.ts          # Socket 消息协议
│   │   │   │   ├── json-schema.ts     # JSONRenderer Schema
│   │   │   │   ├── agent.ts           # Agent 相关类型
│   │   │   │   ├── layout.ts          # 布局相关类型
│   │   │   │   └── index.ts
│   │   │   ├── utils/
│   │   │   │   ├── json-path.ts
│   │   │   │   ├── deep-merge.ts
│   │   │   │   ├── uid.ts             # 轻量 ID 生成
│   │   │   │   ├── type-guards.ts     # 类型守卫
│   │   │   │   └── index.ts
│   │   │   ├── constants/
│   │   │   │   ├── asset-types.ts
│   │   │   │   ├── socket-events.ts
│   │   │   │   └── index.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  ===================== 核心层 =====================
│   │
│   ├── socket-core/                   # @ai-workbench/socket-core
│   │   ├── src/
│   │   │   ├── SocketManager.ts       # WebSocket 连接管理
│   │   │   ├── SocketProvider.tsx      # React Context
│   │   │   ├── useSocket.ts           # 底层 hook
│   │   │   ├── useAssetStream.ts      # 监听某个资产的实时数据流
│   │   │   ├── useAgentStream.ts      # 监听 Agent 消息流
│   │   │   ├── MessageBuffer.ts       # 消息缓冲/背压控制
│   │   │   ├── reconnect.ts           # 重连策略
│   │   │   ├── middleware.ts          # 消息中间件管道
│   │   │   ├── codec.ts              # 编解码(JSON/MsgPack/Protobuf)
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   ├── store/                         # @ai-workbench/store
│   │   ├── src/
│   │   │   ├── AssetStore.ts          # 资产状态管理 (zustand)
│   │   │   ├── AgentStore.ts          # Agent 对话状态管理
│   │   │   ├── LayoutStore.ts         # 布局状态管理
│   │   │   ├── selectors/
│   │   │   │   ├── asset-selectors.ts
│   │   │   │   ├── agent-selectors.ts
│   │   │   │   └── index.ts
│   │   │   ├── middleware/
│   │   │   │   ├── persist.ts         # 持久化中间件
│   │   │   │   ├── devtools.ts        # DevTools 中间件
│   │   │   │   ├── immer.ts           # Immer 中间件
│   │   │   │   └── index.ts
│   │   │   ├── StoreProvider.tsx
│   │   │   ├── useAssetStore.ts
│   │   │   ├── useAgentStore.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   ├── registry/                      # @ai-workbench/registry
│   │   ├── src/
│   │   │   ├── ComponentRegistry.ts   # 组件注册中心
│   │   │   ├── RegistryProvider.tsx    # React Context
│   │   │   ├── useRegistry.ts
│   │   │   ├── built-in.ts            # 内置组件自动注册
│   │   │   ├── lazy-loader.ts         # 懒加载组件工厂
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  =================== 资产组件层 ===================
│   │
│   ├── assets/                        # @ai-workbench/assets
│   │   ├── src/
│   │   │   ├── DataTable/
│   │   │   │   ├── DataTable.tsx
│   │   │   │   ├── DataTable.styles.ts
│   │   │   │   ├── DataTable.types.ts
│   │   │   │   ├── useDataTable.ts
│   │   │   │   ├── columns/
│   │   │   │   │   ├── TextColumn.tsx
│   │   │   │   │   ├── NumberColumn.tsx
│   │   │   │   │   ├── StatusColumn.tsx
│   │   │   │   │   └── index.ts
│   │   │   │   ├── toolbar/
│   │   │   │   │   ├── TableToolbar.tsx
│   │   │   │   │   ├── FilterPanel.tsx
│   │   │   │   │   └── index.ts
│   │   │   │   ├── __tests__/
│   │   │   │   │   └── DataTable.test.tsx
│   │   │   │   ├── __stories__/
│   │   │   │   │   └── DataTable.stories.tsx
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Chart/
│   │   │   │   ├── Chart.tsx
│   │   │   │   ├── Chart.types.ts
│   │   │   │   ├── Chart.styles.ts
│   │   │   │   ├── renderers/
│   │   │   │   │   ├── LineRenderer.tsx
│   │   │   │   │   ├── BarRenderer.tsx
│   │   │   │   │   ├── PieRenderer.tsx
│   │   │   │   │   ├── ScatterRenderer.tsx
│   │   │   │   │   ├── HeatmapRenderer.tsx
│   │   │   │   │   └── index.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── CodeBlock/
│   │   │   │   ├── CodeBlock.tsx
│   │   │   │   ├── CodeBlock.types.ts
│   │   │   │   ├── CodeBlock.styles.ts
│   │   │   │   ├── languages/          # 语言包按需加载
│   │   │   │   │   ├── load-language.ts
│   │   │   │   │   └── index.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Markdown/
│   │   │   │   ├── Markdown.tsx
│   │   │   │   ├── Markdown.types.ts
│   │   │   │   ├── plugins/            # remark/rehype 插件
│   │   │   │   │   ├── math.ts
│   │   │   │   │   ├── mermaid.ts
│   │   │   │   │   └── index.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Terminal/
│   │   │   │   ├── Terminal.tsx
│   │   │   │   ├── Terminal.types.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── JSONViewer/
│   │   │   │   ├── JSONViewer.tsx
│   │   │   │   ├── JSONViewer.types.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── ImageGallery/
│   │   │   │   ├── ImageGallery.tsx
│   │   │   │   ├── ImageGallery.types.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── LogViewer/
│   │   │   │   ├── LogViewer.tsx
│   │   │   │   ├── LogViewer.types.ts
│   │   │   │   ├── VirtualLogList.tsx  # 虚拟滚动
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── FormBuilder/
│   │   │   │   ├── FormBuilder.tsx
│   │   │   │   ├── FormBuilder.types.ts
│   │   │   │   ├── fields/
│   │   │   │   │   ├── TextField.tsx
│   │   │   │   │   ├── SelectField.tsx
│   │   │   │   │   ├── SwitchField.tsx
│   │   │   │   │   ├── SliderField.tsx
│   │   │   │   │   └── index.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Diff/
│   │   │   │   ├── DiffViewer.tsx
│   │   │   │   ├── DiffViewer.types.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Mermaid/
│   │   │   │   ├── Mermaid.tsx
│   │   │   │   ├── Mermaid.types.ts
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── Artifact/               # 通用资产包装容器
│   │   │   │   ├── ArtifactCard.tsx     # 资产卡片壳子
│   │   │   │   ├── ArtifactCard.types.ts
│   │   │   │   ├── ArtifactToolbar.tsx  # 通用操作栏(复制/下载/发送到Agent)
│   │   │   │   ├── ArtifactLoading.tsx  # 流式加载骨架屏
│   │   │   │   ├── ArtifactError.tsx    # 错误兜底
│   │   │   │   ├── __tests__/
│   │   │   │   ├── __stories__/
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   └── index.ts               # 统一导出 (支持 tree-shaking)
│   │   │
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  =================== Agent 组件层 ==================
│   │
│   ├── agent-chat/                    # @ai-workbench/agent-chat
│   │   ├── src/
│   │   │   ├── AgentChat.tsx           # 主组件
│   │   │   ├── AgentChat.types.ts
│   │   │   ├── AgentChat.styles.ts
│   │   │   ├── MessageList/
│   │   │   │   ├── MessageList.tsx
│   │   │   │   ├── MessageBubble.tsx
│   │   │   │   ├── StreamingText.tsx   # 流式文字渲染
│   │   │   │   ├── AssetReference.tsx  # 消息中内嵌的资产引用卡片
│   │   │   │   ├── ThinkingBlock.tsx   # 思考过程折叠块
│   │   │   │   └── index.ts
│   │   │   ├── InputArea/
│   │   │   │   ├── ChatInput.tsx
│   │   │   │   ├── AttachmentBar.tsx   # 附件/资产引用条
│   │   │   │   ├── QuickActions.tsx    # 快捷操作按钮
│   │   │   │   └── index.ts
│   │   │   ├── hooks/
│   │   │   │   ├── useChat.ts          # 对话逻辑 hook
│   │   │   │   ├── useStreamMessage.ts
│   │   │   │   ├── useAutoScroll.ts
│   │   │   │   └── index.ts
│   │   │   ├── __tests__/
│   │   │   ├── __stories__/
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  ================= JSON 渲染引擎层 =================
│   │
│   ├── json-renderer/                 # @ai-workbench/json-renderer
│   │   ├── src/
│   │   │   ├── JSONRenderer.tsx        # 核心渲染器组件
│   │   │   ├── JSONRenderer.types.ts
│   │   │   ├── SchemaValidator.ts      # Schema 校验
│   │   │   ├── layout/
│   │   │   │   ├── LayoutEngine.tsx    # 布局引擎
│   │   │   │   ├── GridLayout.tsx      # 网格布局
│   │   │   │   ├── FlexLayout.tsx      # 弹性布局
│   │   │   │   ├── SplitLayout.tsx     # 分栏布局(左Agent右资产)
│   │   │   │   ├── TabLayout.tsx       # Tab 切换布局
│   │   │   │   ├── StackLayout.tsx     # 堆叠布局
│   │   │   │   ├── FreeLayout.tsx      # 自由拖拽布局
│   │   │   │   └── index.ts
│   │   │   ├── resolver/
│   │   │   │   ├── ComponentResolver.ts    # 根据 type 解析到实际组件
│   │   │   │   ├── DataResolver.ts         # 数据源解析(socket绑定)
│   │   │   │   ├── ExpressionEngine.ts     # 表达式引擎 (条件渲染/数据映射)
│   │   │   │   ├── SlotResolver.ts         # 插槽解析
│   │   │   │   └── index.ts
│   │   │   ├── runtime/
│   │   │   │   ├── SchemaContext.tsx        # Schema 上下文
│   │   │   │   ├── DataContext.tsx          # 数据上下文
│   │   │   │   ├── useSchemaNode.ts         # 消费 Schema 节点
│   │   │   │   ├── useDataBinding.ts        # 数据绑定 hook
│   │   │   │   └── index.ts
│   │   │   ├── __tests__/
│   │   │   ├── __stories__/
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  ==================== 组合层 ====================
│   │
│   ├── workbench/                     # @ai-workbench/workbench
│   │   ├── src/
│   │   │   ├── Workbench.tsx           # 一站式工作台组件
│   │   │   ├── Workbench.types.ts
│   │   │   ├── WorkbenchProvider.tsx    # 整合所有 Provider
│   │   │   ├── presets/
│   │   │   │   ├── chat-and-assets.ts  # 左聊天右资产 预设布局
│   │   │   │   ├── dashboard.ts        # 仪表盘预设
│   │   │   │   ├── code-review.ts      # 代码审查预设
│   │   │   │   └── index.ts
│   │   │   ├── hooks/
│   │   │   │   ├── useWorkbench.ts
│   │   │   │   ├── useAssetPanel.ts
│   │   │   │   └── index.ts
│   │   │   ├── __tests__/
│   │   │   ├── __stories__/
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  ================== 开发者工具 ==================
│   │
│   ├── devtools/                      # @ai-workbench/devtools
│   │   ├── src/
│   │   │   ├── DevtoolsPanel.tsx       # 开发者调试面板
│   │   │   ├── SocketInspector.tsx     # Socket 消息检查器
│   │   │   ├── AssetInspector.tsx      # 资产状态检查器
│   │   │   ├── SchemaEditor.tsx        # JSON Schema 在线编辑
│   │   │   ├── MockServer.ts          # Mock Socket Server
│   │   │   └── index.ts
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   └── tsup.config.ts
│   │
│   │  ===================== CLI =======================
│   │
│   └── cli/                           # @ai-workbench/cli
│       ├── src/
│       │   ├── commands/
│       │   │   ├── init.ts             # 初始化项目
│       │   │   ├── generate.ts         # 生成资产组件模板
│       │   │   ├── dev.ts              # 启动开发环境
│       │   │   └── validate.ts         # 校验 JSON Schema
│       │   └── index.ts
│       ├── templates/
│       │   ├── asset-component/        # 组件模板
│       │   └── workbench-app/          # 项目模板
│       ├── package.json
│       └── tsconfig.json
│
├── apps/
│   │
│   ├── docs/                          # 文档站 (VitePress / Nextra)
│   │   ├── guide/
│   │   │   ├── getting-started.md
│   │   │   ├── architecture.md
│   │   │   ├── theme-customization.md
│   │   │   ├── json-schema-spec.md
│   │   │   ├── socket-protocol.md
│   │   │   ├── custom-assets.md
│   │   │   └── recipes/
│   │   │       ├── chat-and-dashboard.md
│   │   │       ├── code-review-tool.md
│   │   │       └── data-analysis.md
│   │   ├── api/                       # 自动生成的 API 文档
│   │   └── package.json
│   │
│   ├── storybook/                     # Storybook 组件预览
│   │   ├── .storybook/
│   │   │   ├── main.ts
│   │   │   ├── preview.ts
│   │   │   └── manager.ts
│   │   └── package.json
│   │
│   ├── playground/                    # 在线 Playground
│   │   ├── src/
│   │   │   ├── App.tsx
│   │   │   ├── SchemaEditor.tsx       # 左侧编辑 JSON
│   │   │   ├── Preview.tsx            # 右侧实时预览
│   │   │   └── mock-socket.ts         # 模拟 Socket 推送
│   │   └── package.json
│   │
│   └── example-app/                   # 完整示例应用
│       ├── src/
│       │   ├── App.tsx
│       │   ├── custom-assets/         # 演示自定义资产组件
│       │   │   ├── StockChart.tsx
│       │   │   └── KnowledgeGraph.tsx
│       │   ├── schemas/               # 演示 JSON Schema 配置
│       │   │   ├── data-analysis.json
│       │   │   └── code-review.json
│       │   └── main.tsx
│       └── package.json
│
├── tooling/                           # 工程化配置
│   ├── eslint-config/                 # @ai-workbench/eslint-config
│   │   ├── base.js
│   │   ├── react.js
│   │   └── package.json
│   ├── tsconfig/                      # @ai-workbench/tsconfig
│   │   ├── base.json
│   │   ├── react.json
│   │   ├── node.json
│   │   └── package.json
│   └── test-utils/                    # @ai-workbench/test-utils
│       ├── src/
│       │   ├── render.tsx             # 封装 testing-library render
│       │   ├── mock-socket.ts         # Mock Socket 工具
│       │   ├── mock-store.ts          # Mock Store 工具
│       │   ├── fixtures/              # 测试固件
│       │   │   ├── assets.ts
│       │   │   ├── messages.ts
│       │   │   └── schemas.ts
│       │   └── index.ts
│       └── package.json
│
├── turbo.json                         # Turborepo 配置
├── pnpm-workspace.yaml                # pnpm workspace
├── package.json                       # 根 package.json
├── tsconfig.json                      # 根 tsconfig
├── .eslintrc.js
├── .prettierrc
├── commitlint.config.js
├── lint-staged.config.js
├── vitest.workspace.ts                # Vitest 工作区配置
└── README.md
```

---

## 二、包之间的依赖关系图

```
                        ┌──────────────────┐
                        │   @ai-workbench  │
                        │    /workbench    │  ← 一站式组合包
                        └───────┬──────────┘
                  ┌─────────────┼─────────────────┐
                  │             │                  │
                  ▼             ▼                  ▼
         ┌──────────────┐ ┌──────────┐  ┌─────────────────┐
         │  /agent-chat  │ │ /assets  │  │ /json-renderer  │
         └──────┬───────┘ └────┬─────┘  └───────┬─────────┘
                │              │                 │
                │    ┌─────────┼─────────────────┤
                │    │         │                  │
                ▼    ▼         ▼                  ▼
          ┌──────────┐  ┌──────────┐      ┌──────────┐
          │  /store   │  │/registry │      │/registry │
          └────┬─────┘  └────┬─────┘      └────┬─────┘
               │             │                  │
               │    ┌────────┘                  │
               ▼    ▼                           ▼
         ┌─────────────┐                ┌─────────────┐
         │/socket-core  │                │/socket-core │
         └──────┬──────┘                └──────┬──────┘
                │                               │
                ▼                               ▼
          ┌──────────┐                    ┌──────────┐
          │  /theme   │                    │  /theme  │
          └────┬─────┘                    └────┬─────┘
               │                               │
               ▼                               ▼
          ┌──────────┐                    ┌──────────┐
          │  /shared  │                    │  /shared │
          └──────────┘                    └──────────┘
```

---

## 三、关键类型定义（`@ai-workbench/shared`）

```typescript
// packages/shared/src/types/asset.ts

/** 资产类型枚举 - 可通过 Registry 扩展 */
export type BuiltInAssetType =
  | 'DataTable'
  | 'Chart'
  | 'CodeBlock'
  | 'Markdown'
  | 'Terminal'
  | 'JSONViewer'
  | 'ImageGallery'
  | 'LogViewer'
  | 'FormBuilder'
  | 'DiffViewer'
  | 'Mermaid';

/** 允许应用层扩展 */
export type AssetType = BuiltInAssetType | (string & {});

/** 所有资产组件的标准 Props 契约 */
export interface AssetComponentProps<TValue = any> {
  /** 资产数据 */
  value: TValue;
  /** 数据变更回调 */
  onChange?: (value: TValue) => void;
  /** 资产元信息 */
  meta?: AssetMeta;
  /** 是否处于流式加载中 */
  streaming?: boolean;
  /** 主题变体 */
  variant?: 'default' | 'compact' | 'fullscreen';
  /** 自定义样式 */
  className?: string;
  style?: React.CSSProperties;
}

/** 资产元信息 */
export interface AssetMeta {
  id: string;
  type: AssetType;
  title?: string;
  description?: string;
  createdAt: number;
  updatedAt: number;
  /** 关联的 Agent 消息 ID */
  messageId?: string;
  /** 状态 */
  status: 'pending' | 'streaming' | 'complete' | 'error';
  /** 自定义扩展字段 */
  extra?: Record<string, unknown>;
}

/** 资产实例

## 来自你的消息:
这整个架构中我想拿来考察一个资深前端工程师，给我专业的面试题，以及考察点


## 来自 BrainMaker 的消息:
# AI Workbench 架构 — 资深前端工程师面试题库

---

## 第一部分：架构设计能力（开放题）

### 题目 1：Monorepo 包拆分决策

> 在这个架构中，我们把 `theme`、`shared`、`socket`、`widgets`、`json-renderer` 拆成了独立的包。请回答：

**问题：**
- 为什么 `socket` 要独立成包而不是放在 `shared` 里？
- 如果有一个用户只想用 `DataTable` 组件但不需要 Socket 实时能力，当前的依赖关系应该是怎样的？
- 如果未来要出一个 Vue 版本，哪些包可以直接复用，哪些必须重写？请画出依赖图。

**考察点：**
```
✅ 对 Monorepo 包边界划分的理解（关注点分离 vs 过度拆分）
✅ 对依赖方向的理解（单向依赖、禁止循环依赖）
✅ 跨框架复用的抽象能力（纯逻辑层 vs UI层 的分离意识）
✅ 是否理解 peerDependencies 的正确使用场景
```

---

### 题目 2：组件契约设计

> 所有资产组件的基础 Props 都是 `value` + `onChange`。请设计这个类型契约：

**问题：**
```typescript
// 请补全这个类型设计，要求：
// 1. 所有资产组件都遵循 value/onChange 契约
// 2. 支持「只读模式」（Agent 推送的资产展示，用户不可编辑）
// 3. 支持「编辑模式」（用户可以修改资产内容）
// 4. 支持「流式模式」（数据还在通过 socket 持续推送中，组件要表达 loading 状态）
// 5. 组件需要知道自己属于哪种资产类型，但不应该硬编码
// 6. 要支持用户通过泛型自定义 value 的类型

// 请写出 AssetComponentProps 的完整类型定义
```

**追问：**
- `onChange` 应该传完整的新 value 还是 delta（差量）？两种方案的 trade-off 是什么？
- 如果一个 `CodeEditor` 组件的 value 是 `string`，但一个 `DataTable` 的 value 是 `{ columns: Column[]; rows: Row[] }`，如何在保持统一契约的同时支持这种差异？
- 「流式模式」下组件接收到的 value 是不断增长的，如果是一个代码编辑器组件，如何避免每次 value 变化都触发完整的重渲染？

**考察点：**
```
✅ TypeScript 高级类型设计（泛型、联合类型、类型守卫）
✅ 对受控/非受控组件模式的深入理解
✅ 增量更新 vs 全量更新的架构思考
✅ 流式数据场景下的性能意识
```

---

### 题目 3：Registry 注册机制设计

> JSONRenderer 需要根据 JSON 配置中的 `type: "data-table"` 找到对应的组件进行渲染。同时要支持用户在应用层注册自定义组件来覆盖内置组件。

**问题：**
```
请设计 ComponentRegistry 的 API，需要满足：

1. 内置组件注册（SDK 层面）
2. 用户自定义组件注册（应用层面，优先级高于内置）
3. 异步组件注册（组件可以是 lazy(() => import(...))）
4. 注册时校验：如果注册的组件没有实现 AssetComponentProps 契约，TypeScript 编译期就要报错
5. 运行时获取组件时，如果找不到要有 fallback 策略
6. 支持 tree-shaking：没有通过 JSON 引用到的组件不应该被打包进去

请给出完整的 API 设计和关键实现思路。
```

**追问：**
- 第 6 点（tree-shaking 与动态注册）本质上是矛盾的，你怎么解决？
- 如果用户注册了一个有 bug 的组件导致渲染崩溃，如何做到不影响整个页面？

**考察点：**
```
✅ 注册表模式 / 插件化架构的设计经验
✅ 静态分析（tree-shaking）与动态性的矛盾认知
✅ React.lazy + Suspense + ErrorBoundary 的综合运用
✅ TypeScript 泛型约束在「框架级 API」设计中的应用
```

---

## 第二部分：Socket 实时数据架构（核心难点）

### 题目 4：Socket 数据流设计

> 当 Agent 在执行任务时，后端通过 WebSocket 持续推送资产数据。聊天面板要流式显示文本，右侧资产面板要实时更新对应的组件。

**问题：**
```
请设计从 Socket 收到消息到组件更新的完整数据流，需要考虑：

1. 一个 Socket 连接同时推送多种资产类型的数据
   （比如同时推代码、推表格、推图表）
2. 消息可能是「新建资产」、「增量更新资产」、「资产完成」三种状态
3. 聊天面板和资产面板消费同一份数据但展示不同
4. 用户可能在资产还在推送时就开始编辑（写冲突）
5. 断线重连后如何恢复状态
6. 如果推送频率极高（比如逐字符推代码），如何避免渲染抖动

请画出数据流图 + 状态机设计。
```

**考察点：**
```
✅ 对 WebSocket 实际工程问题的理解（不是只会 new WebSocket）
✅ 发布/订阅 + 状态管理的架构能力
✅ 流式数据的缓冲/节流策略
✅ 冲突处理的意识（OT / CRDT / 简单锁 的trade-off）
✅ 对断线重连、消息幂等的工程经验
```

---

### 题目 5：Socket 消息协议设计

> 请设计 Socket 推送资产数据的消息协议。

**问题：**
```typescript
// 请设计消息协议类型，需要满足：
// 1. 每条消息必须有全局递增序号（用于断线重连补发）
// 2. 支持 "create" | "patch" | "complete" | "error" 四种操作
// 3. patch 操作要支持 JSON Patch (RFC 6902) 格式的增量更新
// 4. 每个资产有唯一 ID，一个会话中可能有多个同类型资产
// 5. 要能区分「这条消息属于 Agent 的哪一轮对话」
// 6. 消息要支持二进制资产（如图片）

// 请写出完整的 TypeScript 类型定义
```

**追问：**
- 为什么选 JSON Patch 而不是自定义 diff 格式？有什么缺点？
- 如果 patch 消息到达顺序不对怎么办？
- 二进制数据走 JSON 协议还是单开 binary frame？各自的 trade-off？

**考察点：**
```
✅ 协议设计能力（不是只会写前端组件）
✅ 对 RFC 6902 / JSON Patch 的了解
✅ 对消息有序性、幂等性的工程认知
✅ 二进制数据在 WebSocket 中的处理经验
```

---

## 第三部分：JSONRenderer 核心实现（深度题）

### 题目 6：JSONRenderer 的渲染机制

> 给出如下 JSON 配置：

```json
{
  "version": "1.0",
  "layout": {
    "type": "split-panel",
    "direction": "horizontal",
    "sizes": [30, 70],
    "children": [
      {
        "type": "agent-chat",
        "id": "chat-1",
        "props": { "placeholder": "Ask anything..." }
      },
      {
        "type": "grid",
        "columns": 2,
        "gap": 16,
        "children": [
          {
            "type": "data-table",
            "id": "asset-1",
            "dataSource": { "socketAssetId": "table-001" }
          },
          {
            "type": "code-editor",
            "id": "asset-2",
            "dataSource": { "socketAssetId": "code-001" },
            "props": { "language": "python", "readOnly": true }
          },
          {
            "type": "custom:my-chart",
            "id": "asset-3",
            "dataSource": { "socketAssetId": "chart-001" }
          }
        ]
      }
    ]
  }
}
```

**问题：**
```
1. 请描述 JSONRenderer 拿到这份 JSON 后的完整渲染流程
2. `dataSource.socketAssetId` 是如何与 Socket 推送的数据关联起来的？
3. `custom:my-chart` 这个前缀暗示这是用户注册的自定义组件，
   解析策略应该是什么？
4. 如果 JSON 配置发生变化（比如 Agent 说"再加一个图表"），
   如何做到增量更新 DOM 而不是整个重建？
5. 如何对这份 JSON 做 schema 校验？校验应该发生在什么时机？
```

**考察点：**
```
✅ 对低代码/配置化渲染引擎的设计理解
✅ 虚拟 DOM diff 之上的「配置 diff」思路
✅ 命名空间解析策略
✅ Schema 校验的前移意识（设计期 > 运行期 > 渲染期）
```

---

### 题目 7：性能优化 — 精细化更新

> 在 JSONRenderer 模式下，Socket 每秒推送 50 条消息，涉及 3 个不同的资产。

**问题：**
```
请设计一套机制，确保：

1. asset-1 的数据更新只触发 DataTable 重渲染，不影响 CodeEditor 和 MyChart
2. 如果 50 条消息中有 40 条是给 asset-2 (代码) 的逐字符更新，
   如何合并为一次渲染？
3. 如果用户正在滚动 DataTable 查看数据，新数据推送来了，
   应该怎么处理？（自动滚到底 vs 保持当前位置）
4. 如何利用 React 18+ 的 Concurrent Features 来优化这个场景？

请给出具体的技术方案，不要泛泛而谈。
```

**期望回答的关键词：**
```
✅ 独立 Store Slice / 细粒度订阅（Zustand selector / useSyncExternalStore）
✅ requestAnimationFrame 批量合并 / 微任务合并
✅ useTransition / useDeferredValue 降低实时更新优先级
✅ 虚拟滚动 + scroll anchor 策略
✅ 不应该用 Context 来做高频数据分发（说出原因）
```

---

## 第四部分：工程化能力

### 题目 8：Tree-shaking 与按需引入

**问题：**
```
用户 A 只想用 DataTable 组件：
  import { DataTable } from '@ai-workbench/widgets'

用户 B 想用 JSONRenderer 全家桶：
  import { JSONRenderer } from '@ai-workbench/json-renderer'

请回答：
1. 包的构建产物应该是什么格式？ESM / CJS / UMD？为什么？
2. package.json 的 exports / main / module / sideEffects 应该怎么配？
3. 每个组件一个入口 vs 统一入口 re-export，对 tree-shaking 的影响？
4. CSS 怎么处理？CSS-in-JS / CSS Modules / vanilla-extract 各自对
   tree-shaking 的影响是什么？
5. 如果用户用的是 Webpack 4（不支持 exports map），如何兜底？
```

**考察点：**
```
✅ 对现代打包构建体系的深度理解
✅ ESM 静态分析 vs CJS 动态 require 的本质区别
✅ sideEffects 字段的准确理解
✅ CSS 方案对 tree-shaking 的影响（很多人忽略这点）
```

---

### 题目 9：版本管理与发布策略

**问题：**
```
场景：你修改了 @ai-workbench/shared 中的一个类型定义，
      这个改动导致 @ai-workbench/widgets 和 @ai-workbench/socket
      都需要更新。

1. 你用什么工具管理版本？changeset / lerna / 自研？为什么？
2. 这种情况下版本号应该怎么联动？
3. 如果 shared 的改动是 breaking change（类型签名变了），
   但 widgets 做了适配所以对外不是 breaking change，
   这两个包的版本号分别应该怎么 bump？
4. 如何保证用户不会安装到 shared@2.0 + widgets@1.x 的不兼容组合？
5. 内部开发时如何验证跨包改动不会 break？（不能只靠"手动测一下"）
```

**考察点：**
```
✅ Monorepo 版本管理的实战经验
✅ semver 语义的准确理解
✅ peerDependencies 范围声明的策略
✅ CI 中的集成测试 / 类型检查联动
```

---

## 第五部分：主题系统（考察 CSS 架构能力）

### 题目 10：主题系统设计

**问题：**
```
这个组件库需要支持：
1. 内置亮色/暗色主题
2. 用户完全自定义主题
3. 运行时动态切换（不能刷新页面）
4. 一个页面上可以有两个不同主题的组件实例（比如聊天面板暗色，资产面板亮色）
5. 主题要能影响到 JSONRenderer 中动态渲染的组件

请设计主题系统的技术方案。重点回答：
- 选用什么方案做样式？（CSS Variables / CSS-in-JS / vanilla-extract / Tailwind）
  给出你的选择和理由
- Design Token 的分层设计应该是怎样的？（global token → alias token → component token）
- 同一页面多主题如何实现？（CSS 变量作用域 vs 多套类名 vs runtime style inject）
- 第三方自定义组件如何消费你的主题 token？API 是什么样的？
```

**考察点：**
```
✅ 对 Design Token 体系的理解（不只是"换个颜色"）
✅ CSS 变量作用域的掌握
✅ 同页面多主题的工程实现（很多人没做过）
✅ CSS 方案选型时对 SSR / 性能 / DX 的综合考量
```

---

## 第六部分：编码题（现场写 / 限时）

### 题目 11：实现 `useSocketAsset` Hook

```typescript
/**
 * 请实现这个 Hook，要求：
 *
 * 1. 订阅指定 assetId 的 Socket 数据流
 * 2. 支持 create / patch / complete 三种消息的处理
 * 3. patch 消息使用 JSON Patch (RFC 6902) 应用增量更新
 * 4. 高频消息要做批量合并，不能每条消息都触发 re-render
 * 5. 组件卸载时自动取消订阅
 * 6. 返回值包含 data, status, error
 * 7. 要考虑 StrictMode 下的重复订阅问题
 *
 * 可以假设已有:
 * - socketManager.subscribe(assetId, callback) => unsubscribe
 * - applyPatch(doc, operations) => newDoc  (JSON Patch 实现)
 */

function useSocketAsset<T>(assetId: string): {
  data: T | null;
  status: 'idle' | 'streaming' | 'complete' | 'error';
  error: Error | null;
}
```

**评分维度：**
```
30% — 正确性（订阅/取消订阅/状态流转/patch 应用）
25% — 性能意识（批量合并策略：用 ref 暂存 + rAF/微任务 flush）
20% — 边界处理（assetId 变化时重新订阅、StrictMode、竞态）
15% — TypeScript 类型完整性
10% — 代码可读性和组织
```

---

### 题目 12：实现 `ComponentRegistry`

```typescript
/**
 * 请实现组件注册表，要求：
 *
 * 1. register(type, component) — 注册组件
 * 2. register(type, () => import('...')) — 注册异步组件
 * 3. resolve(type) — 获取组件（返回 React.ComponentType 或 React.lazy 包装）
 * 4. 支持 namespace: register('custom:my-chart', comp)
 * 5. 内置组件 vs 用户组件的优先级处理
 * 6. resolve 失败时返回一个 FallbackComponent 而不是 throw
 * 7. 带有完整的 TypeScript 类型推导
 *
 * 限时 25 分钟
 */
```

---

## 第七部分：系统设计 / 架构辩论题

### 题目 13：架构 Trade-off 辩论

> 请就以下问题给出你的观点并论证：

```
1. 「所有资产组件用 value + onChange 统一契约」这个设计，
   最大的缺陷是什么？你能举出一个用这个契约很别扭的场景吗？
   你会怎么改进？

2. JSONRenderer 这种配置化渲染方案，和直接写 JSX 代码相比，
   长期维护成本真的更低吗？什么情况下它会变成负担？

3. Socket 数据直接灌入全局 Store，组件通过 selector 订阅。
   vs
   Socket 数据通过 React Context 逐层传递。
   vs
   每个组件自己持有 Socket 订阅。
   
   三种方案各自适合什么场景？这个项目应该选哪个？为什么？

4. 如果有一天这个系统要支持「协同编辑」—— 多个用户同时看到
   Agent 推送的资产并且可以同时编辑，现有架构需要怎么改？
   改动有多大？
```

**考察点：**
```
✅ 不盲目认同架构设计，能看到缺陷
✅ 对方案 trade-off 的理性分析能力
✅ 对未来扩展性的预判能力
✅ 对 CRDT / OT 等协同技术的了解程度
```

---

## 面试流程建议

```
总时长: 90-120 分钟

┌─────────────────────────────────────────────────────────┐
│ 阶段 1: 架构设计（30min）                                 │
│   选 题目 1-3 中的 2 题，开放讨论                          │
│   → 考察: 系统设计、抽象能力、权衡取舍                      │
├─────────────────────────────────────────────────────────┤
│ 阶段 2: 核心难点深挖（25min）                              │
│   选 题目 4-7 中的 2 题，追问细节                          │
│   → 考察: Socket实时数据、性能优化、深度技术理解             │
├─────────────────────────────────────────────────────────┤
│ 阶段 3: 编码实现（30min）                                 │
│   题目 11 或 12 选一个，现场编码                           │
│   → 考察: 编码能力、工程习惯、边界处理                      │
├─────────────────────────────────────────────────────────┤
│ 阶段 4: 工程化 + Trade-off（15min）                       │
│   选 题目 8-10 中的 1 题 + 题目 13 的 1-2 个子问题          │
│   → 考察: 工程化深度、批判性思维                            │
└─────────────────────────────────────────────────────────┘

评级标准:
─────────
P7+ (资深): 能独立回答所有题目，编码题 25min 内完成 80%+
P7  (高级): 架构题有思路但不全面，编码题能完成核心逻辑
P6  (中级): 能回答工程化题目，架构题需引导，编码题需要提示
P5- (初级): 大部分题目需要引导，缺乏系统设计思维
```

---

## 评分参考：区分「背八股」vs「真正有经验」

| 维度 | 背八股的回答 | 有经验的回答 |
|------|-------------|-------------|
| Tree-shaking | "ESM 支持静态分析" | "sideEffects 标记不够，CSS 文件也要处理，而且 barrel file 的 re-export 在某些 bundler 版本下会失效" |
| Socket 性能 | "用节流" | "逐字符推送场景下 throttle 会丢中间数据，应该用 buffer + rAF flush，且要区分追加型数据和替换型数据的合并策略" |
| 状态管理 | "用 Redux/Zustand" | "高频 socket 数据不应该进 React 状态，应该用 ref 暂存 + useSyncExternalStore 精确订阅，避免无关组件 re-render" |
| 主题系统 | "用 CSS 变量" | "CSS 变量解决运行时切换，但 TypeScript 要有 token 的类型约束，否则用户拼错变量名没有提示，所以需要一层类型安全的 useToken() API" |
| 组件契约 | "value + onChange" | "纯 value/onChange 对于 DataTable 的排序/筛选/分页等内部状态放哪里是个问题，需要区分 controlled state 和 internal state" |

## 来自你的消息:
全都没有答案，请你按70分钟的流程来，帮我选题然后附带答案列给我


## 来自 BrainMaker 的消息:
# AI Workbench 架构 — 资深前端工程师面试题（70分钟，含标准答案）

---

## 面试流程总览

| 阶段 | 时间 | 题目 | 考察维度 |
|------|------|------|----------|
| 热身 | 5 min | 第1题：Monorepo 工程化 | 基础工程素养 |
| 核心一 | 15 min | 第2题：组件契约类型设计 | TypeScript 高级能力 |
| 核心二 | 15 min | 第3题：Socket 实时数据流 | 架构设计 + 状态管理 |
| 核心三 | 15 min | 第4题：JSONRenderer 设计 | 动态渲染 + 插件化 |
| 深水区 | 10 min | 第5题：Tree-shaking 与按需加载 | 打包原理 + 工程化深度 |
| 综合 | 10 min | 第6题：性能优化场景题 | 实战经验 + 系统性思维 |

---

## 第1题：Monorepo 工程化（5 min 热身）

### 题面

> 这个项目使用 Monorepo 管理，拆分了 `@ai-workbench/theme`、`@ai-workbench/shared`、`@ai-workbench/socket`、`@ai-workbench/widgets`、`@ai-workbench/json-renderer` 等包。

**Q1**: 为什么 `socket` 要独立成包而不是放在 `shared` 里？

**Q2**: 包之间的依赖方向应该是怎样的？如果 `widgets` 和 `socket` 互相依赖了会怎样？

**Q3**: 你会用什么工具链搭建这个 Monorepo？为什么？

---

### 标准答案

**Q1 答案：**

`socket` 独立成包有三个原因：

1. **可选依赖**：用户如果只想用 `DataTable` 做静态展示，不需要 WebSocket 能力。如果 socket 放在 shared 里，shared 被所有包依赖，导致 socket 代码无法被排除。
2. **关注点分离**：`shared` 是纯类型 + 纯工具函数（零副作用），`socket` 涉及网络连接、重连策略、心跳等有副作用的运行时逻辑，生命周期管理方式完全不同。
3. **跨框架复用**：`socket` 如果设计成纯逻辑层（不依赖 React），未来出 Vue 版本时可以直接复用。

> **加分点**：提到 `shared` 应该是 `dependencies` 的叶子节点（被所有人依赖但不依赖别人），而 `socket` 是中间层。

**Q2 答案：**

正确的依赖方向（单向无环）：

```
json-renderer → widgets → socket → shared → theme
                   ↘        ↗
                    shared
```

```
theme ← shared ← socket ← widgets ← json-renderer
                  shared ←┘
```

核心原则：**依赖方向单向流动，上层依赖下层，下层不知道上层的存在**。

如果 `widgets` 和 `socket` 互相依赖：
- 构建工具无法确定编译顺序
- pnpm/turborepo 的拓扑排序会失败或报警
- 解决方案：提取共同依赖到 `shared`，或通过**依赖反转**（socket 定义接口，widgets 实现注入）

**Q3 答案：**

推荐 **pnpm workspace + Turborepo**：

| 工具 | 选择 | 理由 |
|------|------|------|
| 包管理 | pnpm workspace | 硬链接节省磁盘，严格依赖隔离（不会幽灵依赖） |
| 任务编排 | Turborepo | 增量构建缓存、拓扑感知的并行执行 |
| 版本发布 | Changesets | 独立版本管理，自动生成 CHANGELOG |
| 构建工具 | tsup（基于 esbuild） | 同时输出 ESM/CJS，速度快，配置简单 |

> **加分点**：能说出 pnpm 的 `node_modules/.pnpm` 结构如何避免幽灵依赖；或者能对比 Nx vs Turborepo 的取舍。

---

## 第2题：组件契约类型设计（15 min）

### 题面

> 所有资产组件的基础 Props 都遵循 `value` + `onChange` 契约。请写出完整的 TypeScript 类型设计，满足以下要求：

1. 所有资产组件都遵循 `value`/`onChange` 契约
2. 支持「只读模式」（Agent 推送的资产展示，用户不可编辑）
3. 支持「流式模式」（数据还在推送中，组件需要表达 loading/streaming 状态）
4. 通过泛型支持不同资产的 value 类型（比如 CodeEditor 是 `string`，DataTable 是 `{ columns, rows }`）
5. `onChange` 应该传完整的新 value 还是 delta？给出你的思考

---

### 标准答案

```typescript
// ==================== 基础契约 ====================

/** 资产类型枚举 */
type AssetType = 'code-editor' | 'data-table' | 'chart' | 'markdown' | 'image' | 'form' | string;

/** 组件的交互模式 */
type InteractionMode = 'readonly' | 'editable';

/** 数据的流式状态 */
type StreamingStatus = 'idle' | 'streaming' | 'complete' | 'error';

/** 流式上下文（所有组件都能感知到的 socket 推送状态） */
interface StreamingContext {
  status: StreamingStatus;
  /** 0~1 表示进度，null 表示不确定 */
  progress: number | null;
  /** 流式错误信息 */
  error?: string;
}

/** 核心契约：所有资产组件必须实现这个 Props */
interface AssetComponentProps<V = unknown> {
  /** 资产的唯一标识（用于 socket 推送关联） */
  assetId: string;
  /** 资产类型 */
  assetType: AssetType;
  /** 当前值 - 受控 */
  value: V;
  /** 值变更回调 - 传完整新值 */
  onChange?: (newValue: V) => void;
  /** 交互模式 */
  mode: InteractionMode;
  /** 流式状态上下文 */
  streaming: StreamingContext;
  /** 主题可以通过 context 拿，这里不放 */
}

// ==================== 具体组件示例 ====================

/** CodeEditor 的 value 类型 */
interface CodeEditorValue {
  code: string;
  language: string;
}

/** DataTable 的 value 类型 */
interface DataTableValue {
  columns: Array<{ key: string; title: string; dataType: string }>;
  rows: Array<Record<string, unknown>>;
}

/** 类型安全的具体组件 Props */
type CodeEditorProps = AssetComponentProps<CodeEditorValue>;
type DataTableProps = AssetComponentProps<DataTableValue>;

// ==================== 注册约束 ====================

/** 
 * 注册到 Registry 的组件必须满足这个约束
 * 确保 TypeScript 编译期就能发现不合规的组件
 */
type AssetComponent<V = any> = React.ComponentType<AssetComponentProps<V>>;
```

**Q5 关于 onChange 传完整值 vs delta 的答案：**

**推荐：默认传完整值，可选支持 delta。**

```typescript
interface AssetComponentProps<V = unknown> {
  value: V;
  /** 主回调：传完整的新 value */
  onChange?: (newValue: V) => void;
  /** 可选：增量回调，用于大数据量场景 */
  onDelta?: (delta: AssetDelta<V>) => void;
}

type AssetDelta<V> = {
  op: 'replace' | 'append' | 'remove' | 'patch';
  path?: string;        // JSONPath
  value?: Partial<V>;
};
```

| 维度 | 完整值 | Delta |
|------|--------|-------|
| **简单性** | ✅ 简单直观，调试方便 | ❌ 需要定义 delta 协议 |
| **性能** | ❌ 大数据量时序列化开销大 | ✅ 只传变化部分 |
| **幂等性** | ✅ 天然幂等，最后一次推送即最终状态 | ❌ delta 顺序错乱会出问题 |
| **流式场景** | ❌ CodeEditor 内容 100KB 时每次全量不合理 | ✅ append 操作天然适合流式 |

> **结论**：基础契约用完整值（简单可靠，大部分资产组件的 value 不大）。对于 CodeEditor 这种流式追加场景，提供 `onDelta` 作为可选优化路径。

**考察评判标准：**

```
60分：能写出基础的泛型 Props，有 value + onChange
70分：考虑到 readonly/editable 模式
80分：考虑到流式状态，且知道用联合类型或独立字段表达
90分：能分析 完整值 vs delta 的 trade-off，给出分层方案
95分：考虑到注册时的类型约束，以及 assetId 用于 socket 关联
```

---

## 第3题：Socket 实时数据流（15 min 核心）

### 题面

> Agent 执行任务时，后端通过 WebSocket 推送消息。消息中既有聊天文本流（一个字一个字），又有资产数据（一个表格、一段代码等）。要求：
> 1. 左侧聊天面板流式输出文字
> 2. 右侧资产面板实时刷新对应组件
> 3. 一次会话可能同时推送多个资产

**请设计：**
- Socket 消息协议（JSON 结构）
- 前端状态管理方案（从 socket 到组件渲染的完整链路）
- 如果 socket 断连了怎么办？

---

### 标准答案

#### 一、Socket 消息协议

```typescript
/** Socket 推送的消息统一信封 */
interface SocketMessage {
  /** 消息ID，用于去重/幂等 */
  msgId: string;
  /** 会话ID */
  sessionId: string;
  /** 消息时间戳 */
  timestamp: number;
  /** 消息类型 */
  type: 'chat-delta' | 'asset-update' | 'asset-complete' | 'session-end' | 'error' | 'heartbeat';
  /** 具体载荷，根据 type 不同而不同 */
  payload: ChatDeltaPayload | AssetUpdatePayload | AssetCompletePayload | ErrorPayload;
}

/** 聊天流式文本 */
interface ChatDeltaPayload {
  /** 追加的文本片段 */
  delta: string;
  /** 当前消息的角色 */
  role: 'assistant';
  /** 该文本中是否引用了某个资产（用于聊天中嵌入资产卡片） */
  assetRef?: string;  // assetId
}

/** 资产增量更新 */
interface AssetUpdatePayload {
  assetId: string;
  assetType: AssetType;
  /** 资产标题 */
  title?: string;
  /** 增量数据 */
  delta: {
    op: 'replace' | 'append' | 'patch';
    path?: string;
    value: unknown;
  };
}

/** 资产推送完成 */
interface AssetCompletePayload {
  assetId: string;
  /** 完整的最终值（用于校验/纠错） */
  finalValue: unknown;
  /** 校验和，用于客户端验证增量拼接结果是否正确 */
  checksum?: string;
}
```

#### 二、状态管理链路

```
WebSocket
   │
   ▼
SocketManager (packages/socket)        ← 纯逻辑层，不依赖 React
   │  - 连接管理、重连、心跳
   │  - 消息解析、分发
   │  - 内部用 EventEmitter
   │
   ▼
SocketProvider (packages/socket)        ← React Context 桥接层
   │
   ├──▶ useChatStream() hook ──▶ 聊天面板（左侧）
   │     返回: { messages, isStreaming }
   │     内部: 监听 'chat-delta' 事件，拼接文本
   │
   └──▶ useAsset(assetId) hook ──▶ 资产组件（右侧）
         返回: { value, streaming: StreamingContext }
         内部: 监听 'asset-update' / 'asset-complete' 事件
```

**核心 Store 设计（推荐用 Zustand）：**

```typescript
interface AssetStore {
  /** 所有资产的状态 */
  assets: Map<string, {
    assetId: string;
    assetType: AssetType;
    value: unknown;
    streaming: StreamingContext;
  }>;

  /** 聊天消息列表 */
  chatMessages: Array<{
    role: 'user' | 'assistant';
    content: string;
    assetRefs: string[];
  }>;

  // Actions
  appendChatDelta: (delta: string, assetRef?: string) => void;
  updateAsset: (payload: AssetUpdatePayload) => void;
  completeAsset: (payload: AssetCompletePayload) => void;
}
```

**为什么选 Zustand 而不是 Redux/Jotai/Context：**

| 方案 | 优劣 |
|------|------|
| Redux | 太重，这个场景需要极高频的状态更新（每秒几十次 chat delta），Redux 的中间件管道开销不必要 |
| React Context | 高频更新会导致 Provider 下所有消费者重渲染，性能灾难 |
| Jotai | 可以，但原子化在这个场景下管理资产集合比较繁琐 |
| **Zustand** | ✅ 订阅粒度精确（selector），✅ 可在 React 外部调用（socket 回调里直接 `store.getState().updateAsset()`），✅ 轻量 |

**关键性能优化 — selector 隔离：**

```typescript
// ✅ 每个资产组件只订阅自己的 assetId，其他资产变化不会触发重渲染
function useAsset(assetId: string) {
  return useAssetStore(
    useCallback(
      (state) => state.assets.get(assetId),
      [assetId]
    ),
    shallow  // 浅比较
  );
}
```

#### 三、断连处理

```typescript
class SocketManager {
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 10;

  // 指数退避重连
  private getReconnectDelay(): number {
    return Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
    // 1s → 2s → 4s → 8s → ... → 最大30s
  }

  private onClose() {
    this.scheduleReconnect();
  }

  private async onReconnected() {
    // 重连后的数据恢复策略：
    // 1. 发送最后收到的 msgId 给服务端
    // 2. 服务端从该 msgId 之后重放缺失的消息
    // 3. 对于 asset-complete 过的资产，服务端直接发 finalValue 快照
    this.send({
      type: 'sync',
      lastMsgId: this.lastReceivedMsgId,
      sessionId: this.sessionId
    });
  }
}
```

**考察评判标准：**

```
60分：能设计出基本的消息格式，知道用 type 区分消息类型
70分：能画出 socket → store → 组件 的链路，知道用 hooks 消费
80分：能说出为什么不能用 React Context 做高频更新，选择合适的状态管理
85分：设计了 selector 隔离，每个组件只订阅自己的资产
90分：考虑了断连重连 + 消息重放/幂等
95分：设计了 checksum 校验机制、考虑了消息乱序问题
```

---

## 第4题：JSONRenderer 设计（15 min 核心）

### 题面

> `JSONRenderer` 接收一个 JSON Schema 就能渲染出完整页面。请设计：
> 1. JSON Schema 的结构
> 2. JSONRenderer 如何找到并渲染对应组件
> 3. 如何支持布局（比如左右分栏、tabs）
> 4. 如何处理组件加载失败

---

### 标准答案

#### 一、JSON Schema 设计

```typescript
/** 页面 Schema */
interface PageSchema {
  /** Schema 版本号，用于未来兼容 */
  version: '1.0';
  /** 页面标题 */
  title?: string;
  /** 页面级别配置 */
  config?: {
    theme?: 'light' | 'dark';
    layout?: 'flex' | 'grid';
  };
  /** 组件树 - 根节点 */
  root: ComponentNode;
}

/** 组件节点（递归结构） */
interface ComponentNode {
  /** 节点ID（唯一标识，也用于关联 assetId） */
  id: string;
  /** 组件类型 - 对应 Registry 中注册的 key */
  type: string;  // 'data-table' | 'code-editor' | 'layout-row' | ...
  /** 传给组件的 props（不含 value/onChange，这些由框架注入） */
  props?: Record<string, unknown>;
  /** 数据绑定 - 声明这个组件的 value 从哪来 */
  binding?: {
    /** 关联的资产ID（用于 socket 推送匹配） */
    assetId: string;
    /** 可选：从资产 value 中提取部分数据的路径 */
    path?: string;  // 如 '$.summary' 
  };
  /** 子节点 - 用于布局组件 */
  children?: ComponentNode[];
  /** 样式覆盖 */
  style?: React.CSSProperties;
  /** 条件渲染 */
  visible?: {
    /** 依赖的资产ID */
    assetId: string;
    /** 条件表达式，简单场景用 JSONPath 判空即可 */
    condition: 'exists' | 'not-empty';
  };
}
```

**一个实际的 JSON 示例：**

```json
{
  "version": "1.0",
  "title": "数据分析报告",
  "root": {
    "id": "root",
    "type": "layout-tabs",
    "children": [
      {
        "id": "tab-overview",
        "type": "layout-column",
        "props": { "tabTitle": "概览", "gap": 16 },
        "children": [
          {
            "id": "summary",
            "type": "markdown",
            "binding": { "assetId": "asset-001" }
          },
          {
            "id": "metrics",
            "type": "chart",
            "binding": { "assetId": "asset-002" },
            "props": { "chartType": "bar" }
          }
        ]
      },
      {
        "id": "tab-detail",
        "type": "layout-column",
        "props": { "tabTitle": "明细" },
        "children": [
          {
            "id": "table",
            "type": "data-table",
            "binding": { "assetId": "asset-003" }
          }
        ]
      }
    ]
  }
}
```

#### 二、JSONRenderer 核心渲染逻辑

```typescript
function JSONRenderer({ schema }: { schema: PageSchema }) {
  return (
    <ThemeProvider preset={schema.config?.theme}>
      <ErrorBoundary fallback={<PageErrorFallback />}>
        <NodeRenderer node={schema.root} />
      </ErrorBoundary>
    </ThemeProvider>
  );
}

function NodeRenderer({ node }: { node: ComponentNode }) {
  // 1. 从 Registry 获取组件
  const Component = useRegisteredComponent(node.type);

  // 2. 如果有 binding，从 AssetStore 获取数据
  const assetState = useAsset(node.binding?.assetId);

  // 3. 处理条件渲染
  const visible = useVisibility(node.visible);
  if (!visible) return null;

  // 4. 组装 props
  const injectedProps: AssetComponentProps = {
    assetId: node.binding?.assetId ?? node.id,
    assetType: node.type,
    value: node.binding?.path
      ? jsonPath(assetState?.value, node.binding.path)
      : assetState?.value,
    onChange: (newValue) => {
      assetStore.updateLocalValue(node.binding!.assetId, newValue);
    },
    mode: assetState?.streaming.status === 'streaming' ? 'readonly' : 'editable',
    streaming: assetState?.streaming ?? { status: 'idle', progress: null },
    ...node.props,
  };

  // 5. 渲染（含 ErrorBoundary 隔离）
  return (
    <ErrorBoundary fallback={<ComponentErrorFallback type={node.type} />}>
      <Suspense fallback={<ComponentSkeleton type={node.type} />}>
        <Component {...injectedProps} style={node.style}>
          {node.children?.map((child) => (
            <NodeRenderer key={child.id} node={child} />
          ))}
        </Component>
      </Suspense>
    </ErrorBoundary>
  );
}
```

#### 三、布局组件

布局组件本身也是注册在 Registry 中的组件，只是它们不绑定 assetId，而是负责排列 children：

```typescript
// 内置的布局组件（也通过 Registry 注册）
const builtinLayouts = {
  'layout-row':    LayoutRow,     // 水平排列
  'layout-column': LayoutColumn,  // 垂直排列
  'layout-grid':   LayoutGrid,   // 网格
  'layout-tabs':   LayoutTabs,   // 标签页
  'layout-split':  LayoutSplit,  // 可拖拽分栏
};
```

#### 四、错误隔离策略

```
Page ErrorBoundary
  ├── Tab 1
  │    ├── Component ErrorBoundary → Markdown ✅
  │    └── Component ErrorBoundary → Chart ❌ → 显示 "图表加载失败" 卡片
  └── Tab 2
       └── Component ErrorBoundary → DataTable ✅
```

- 每个 ComponentNode 外包一层 `ErrorBoundary`
- 崩溃的组件显示错误卡片，不影响兄弟组件
- 错误卡片提供「重试」按钮（重新 mount 组件）

**考察评判标准：**

```
60分：能设计出基本的 JSON 结构，有 type + props + children
70分：设计了 binding 机制将组件与 socket 资产关联
80分：渲染逻辑中有 ErrorBoundary + Suspense
85分：布局组件也作为 Registry 中的一等公民，而非硬编码
90分：考虑了条件渲染、JSONPath 数据提取
95分：讨论了 Schema 版本号的兼容策略、以及 Schema 校验（ajv / zod）
```

---

## 第5题：Tree-shaking 与按需加载（10 min 深水区）

### 题面

> 要求资产组件支持 tree-shaking，用户 `import { DataTable } from '@ai-workbench/widgets'` 时只打包 DataTable 相关代码。但同时 JSONRenderer 需要根据 JSON 中的 `type` 字符串动态找到组件。

**这两个需求本质上是矛盾的，你怎么解决？**

---

### 标准答案

**矛盾分析：**

- **Tree-shaking** 依赖 **静态分析**：打包器需要在编译时就知道哪些 `export` 被 `import` 了
- **动态注册** 依赖 **运行时**：`registry.get("data-table")` 这种字符串查找，打包器无法静态分析

**解决方案：分两种使用模式，提供不同的入口**

```typescript
// ========== 模式 1: 直接使用组件（支持 tree-shaking）==========
// 用户手动 import 单个组件，完美 tree-shaking
import { DataTable } from '@ai-workbench/widgets';
// 或更极致的子路径导入
import { DataTable } from '@ai-workbench/widgets/data-table';

// ========== 模式 2: JSONRenderer 模式（需要手动注册）==========
// 用户在入口文件显式注册需要的组件
import { createRegistry } from '@ai-workbench/json-renderer';
import { DataTable } from '@ai-workbench/widgets';
import { Chart } from '@ai-workbench/widgets';

const registry = createRegistry({
  'data-table': DataTable,
  'chart': Chart,
  // 只注册了这两个 → 只有这两个会被打包
});

// 然后传给 JSONRenderer
<JSONRenderer schema={schema} registry={registry} />
```

**进阶方案：懒注册（Lazy Registration）**

```typescript
const registry = createRegistry({
  // 不是直接注册组件，而是注册 loader 函数
  // 打包器会做 code-splitting，只有 JSON 中出现了这个 type 才会加载
  'data-table': () => import('@ai-workbench/widgets/data-table'),
  'chart': () => import('@ai-workbench/widgets/chart'),
  'code-editor': () => import('@ai-workbench/widgets/code-editor'),
});

// Registry 内部实现
class ComponentRegistry {
  private loaders: Map<string, () => Promise<{ default: AssetComponent }>>;
  private cache: Map<string, AssetComponent> = new Map();

  resolve(type: string): React.LazyExoticComponent<AssetComponent> {
    if (this.cache.has(type)) return this.cache.get(type)!;

    const loader = this.loaders.get(type);
    if (!loader) return FallbackComponent;

    // React.lazy 搭配 Suspense 使用
    return React.lazy(async () => {
      const mod = await loader();
      this.cache.set(type, mod.default);
      return mod;
    });
  }
}
```

**包的构建配置（tsup）保障 tree-shaking：**

```typescript
// packages/widgets/tsup.config.ts
export default defineConfig({
  entry: {
    // 主入口
    index: 'src/index.ts',
    // 每个组件单独入口 → 支持子路径导入
    'data-table': 'src/data-table/index.ts',
    'code-editor': 'src/code-editor/index.ts',
    'chart': 'src/chart/index.ts',
  },
  format: ['esm', 'cjs'],
  dts: true,
  splitting: true,        // 公共依赖自动提取
  treeshake: true,
  external: ['react', 'react-dom'],  // peer deps 不打包
});

// packages/widgets/package.json
{
  "name": "@ai-workbench/widgets",
  "sideEffects": false,    // ← 关键！告诉打包器所有模块无副作用
  "exports": {
    ".": {
      "import": "./dist/index.mjs",
      "require": "./dist/index.cjs"
    },
    "./data-table": {
      "import": "./dist/data-table.mjs",
      "require": "./dist/data-table.cjs"
    }
    //

## 来自你的消息:
继续


## 来自 BrainMaker 的消息:
# AI Workbench 架构 — 资深前端工程师面试题（续）

---

## 第2题：组件契约类型设计（15 min）（续）

### 题面

> 所有资产组件都遵循 `value` + `onChange` 契约。请写出完整的 TypeScript 类型定义，要求：
>
> 1. 支持泛型，不同组件的 value 类型不同
> 2. 支持三种模式：只读（readonly）、编辑（edit）、流式（streaming）
> 3. 流式模式下需要表达"数据还在推送中"的状态
> 4. 设计要能让 TypeScript 在编译期就阻止错误用法（例如只读模式下传 onChange 应该报错或无效）

**追问（写完后问）：**
- `onChange` 应该传完整新值还是差量（delta）？trade-off 是什么？
- 流式模式下 CodeEditor 收到不断增长的 value，如何避免全量重渲染？

---

### 标准答案

```typescript
// ==================== 基础类型 ====================

/** 资产组件的三种工作模式 */
type AssetMode = 'readonly' | 'edit' | 'streaming';

/** 流式状态元数据 */
interface StreamingMeta {
  /** 数据是否还在持续推送 */
  isStreaming: boolean;
  /** 已接收的数据进度（可选，0-1） */
  progress?: number;
  /** 当前数据是否为最终版本 */
  isFinal: boolean;
}

/** 所有资产组件的基础 Props（不含模式区分） */
interface AssetBaseProps<V = unknown> {
  /** 资产唯一标识 */
  assetId: string;
  /** 资产类型标识（如 "code-editor"、"data-table"） */
  assetType: string;
  /** 当前值 */
  value: V;
  /** 自定义 className */
  className?: string;
  /** 自定义 style */
  style?: React.CSSProperties;
}

// ==================== 按模式区分的 Props（条件类型） ====================

/** 只读模式：没有 onChange */
interface ReadonlyAssetProps<V = unknown> extends AssetBaseProps<V> {
  mode: 'readonly';
  onChange?: never;       // 编译期阻止传入
  streamingMeta?: never;
}

/** 编辑模式：必须有 onChange */
interface EditableAssetProps<V = unknown> extends AssetBaseProps<V> {
  mode: 'edit';
  onChange: (newValue: V) => void;
  streamingMeta?: never;
}

/** 流式模式：有 streamingMeta，onChange 可选（流完后可能进入编辑态） */
interface StreamingAssetProps<V = unknown> extends AssetBaseProps<V> {
  mode: 'streaming';
  onChange?: (newValue: V) => void;
  streamingMeta: StreamingMeta;
}

// ==================== 最终联合类型 ====================

/** 资产组件的完整 Props 类型 */
type AssetComponentProps<V = unknown> =
  | ReadonlyAssetProps<V>
  | EditableAssetProps<V>
  | StreamingAssetProps<V>;

// ==================== 使用示例 ====================

// CodeEditor 的 value 类型
interface CodeEditorValue {
  language: string;
  code: string;
}

// DataTable 的 value 类型
interface DataTableValue {
  columns: { key: string; title: string; type: 'string' | 'number' }[];
  rows: Record<string, unknown>[];
}

// 组件定义
const CodeEditor: React.FC<AssetComponentProps<CodeEditorValue>> = (props) => {
  // 通过判别联合（discriminated union）实现类型收窄
  if (props.mode === 'edit') {
    props.onChange({ language: 'ts', code: '...' }); // ✅ 类型安全
  }
  if (props.mode === 'readonly') {
    // props.onChange(); // ❌ 编译报错，readonly 没有 onChange
  }
  if (props.mode === 'streaming') {
    console.log(props.streamingMeta.isStreaming); // ✅ 类型安全
  }
  return <div />;
};
```

**追问答案 — onChange 传全量 vs 差量：**

| 维度 | 全量（Full Value） | 差量（Delta/Patch） |
|------|-------------------|-------------------|
| 实现复杂度 | 低，直接 `setState(newValue)` | 高，需要定义 patch 协议（如 JSON Patch RFC 6902） |
| 性能 | 大对象时有拷贝开销 | 只传变化部分，网络/内存友好 |
| Undo/Redo | 需要存储完整快照，内存大 | 只存 patch 栈，正向/反向操作清晰 |
| 协同编辑 | 几乎不可能 | 天然适合 OT/CRDT |
| 调试友好 | 可以直接 `console.log(value)` 看全貌 | 需要回放 patch 序列才能看全貌 |

**推荐策略：**
```
对外 API：onChange 传全量（降低使用门槛）
内部实现：用 Immer 做 structural sharing，自动算 diff
Socket 传输：传 delta（节省带宽）
Undo/Redo：基于 Immer 的 patches
```

**追问答案 — 流式模式下避免全量重渲染：**

```typescript
// 方案1: 使用 ref + 命令式 API（适合编辑器类组件）
const CodeEditor: React.FC<AssetComponentProps<CodeEditorValue>> = (props) => {
  const editorRef = useRef<MonacoEditor>(null);
  const prevCodeRef = useRef<string>('');

  useEffect(() => {
    if (props.mode === 'streaming' && editorRef.current) {
      const newCode = props.value.code;
      const prevCode = prevCodeRef.current;

      if (newCode.startsWith(prevCode)) {
        // 增量追加：只插入新增部分，不触发整个组件 re-render
        const delta = newCode.slice(prevCode.length);
        const model = editorRef.current.getModel();
        const endPos = model.getFullModelRange().getEndPosition();
        model.applyEdits([{
          range: new Range(endPos.lineNumber, endPos.column, endPos.lineNumber, endPos.column),
          text: delta,
        }]);
      } else {
        // 非追加场景（替换），回退到全量设置
        editorRef.current.setValue(newCode);
      }
      prevCodeRef.current = newCode;
    }
  }, [props.value.code]);

  return <MonacoEditor ref={editorRef} />;
};

// 方案2: 对于非编辑器组件，使用 useMemo + 分片渲染
// 将 value 拆成「已确认部分」和「流式尾部」，只重渲染尾部
```

### 评分要点

```
60分（及格）：能写出泛型 + value/onChange 的基本契约
70分（中等）：能用联合类型区分模式，编译期约束正确
80分（良好）：能用 discriminated union 实现类型收窄，streaming 设计合理
90分（优秀）：追问回答到位，能讲清楚全量 vs delta 的 trade-off
95分（卓越）：提出 Immer patches、命令式编辑器 API 等实战方案
```

---

## 第3题：Socket 实时数据流架构（15 min）

### 题面

> 后端通过 WebSocket 向前端推送数据，消息格式如下：

```typescript
// 后端推送的 Socket 消息
interface SocketMessage {
  type: 'asset_delta' | 'asset_complete' | 'chat_token' | 'agent_status';
  payload: {
    assetId?: string;
    assetType?: string;      // "code-editor" | "data-table" | ...
    delta?: unknown;          // 增量数据
    fullValue?: unknown;      // 完整数据（complete 时）
    token?: string;           // chat 流式 token
    status?: 'thinking' | 'running' | 'done' | 'error';
  };
  timestamp: number;
  sequence: number;           // 消息序号，用于检测丢包
}
```

**请设计：**
1. 从 WebSocket 收到消息 → 到组件渲染的完整数据流架构
2. 需要考虑：消息分发、状态管理、数据合并、组件更新
3. 画出数据流图（用文字描述即可）

**追问：**
- 如果网络断连又重连，期间丢了 5 条 `asset_delta` 消息，怎么处理？
- 如果 1 秒内收到了 200 条 `chat_token` 消息，怎么优化？

---

### 标准答案

**数据流架构图：**

```
WebSocket
    │
    ▼
┌──────────────────────────┐
│  SocketManager（单例）     │   ← @ai-workbench/socket
│  - 连接管理 / 重连 / 心跳   │
│  - 消息反序列化 & 校验      │
│  - sequence 检测丢包        │
└──────────┬───────────────┘
           │ 发布消息
           ▼
┌──────────────────────────┐
│  MessageDispatcher        │   ← 按 type 分发
│  - asset_delta  → AssetStore
│  - asset_complete → AssetStore
│  - chat_token   → ChatStore
│  - agent_status → AgentStore
└──────────┬───────────────┘
           │
    ┌──────┼──────────┐
    ▼      ▼          ▼
┌───────┐ ┌───────┐ ┌───────┐
│Asset  │ │Chat   │ │Agent  │   ← Zustand stores
│Store  │ │Store  │ │Store  │
└───┬───┘ └───┬───┘ └───┬───┘
    │         │         │
    ▼         ▼         ▼
┌───────┐ ┌───────┐ ┌───────┐
│Asset  │ │Chat   │ │Agent  │   ← React 组件（通过 selector 订阅）
│Panel  │ │Panel  │ │Status │
└───────┘ └───────┘ └───────┘
```

**核心实现：**

```typescript
// ==================== SocketManager ====================
class SocketManager {
  private ws: WebSocket | null = null;
  private listeners = new Map<string, Set<(payload: any) => void>>();
  private lastSequence = -1;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000; // 指数退避起始值

  connect(url: string) {
    this.ws = new WebSocket(url);

    this.ws.onmessage = (event) => {
      const message: SocketMessage = JSON.parse(event.data);

      // 丢包检测
      if (message.sequence > this.lastSequence + 1) {
        console.warn(`丢包检测: 期望 ${this.lastSequence + 1}, 收到 ${message.sequence}`);
        this.requestResync(); // 请求服务端重发
      }
      this.lastSequence = message.sequence;

      // 分发消息
      const handlers = this.listeners.get(message.type);
      handlers?.forEach(handler => handler(message.payload));
    };

    this.ws.onclose = () => this.handleReconnect();
  }

  on(type: SocketMessage['type'], handler: (payload: any) => void) {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, new Set());
    }
    this.listeners.get(type)!.add(handler);
    return () => this.listeners.get(type)!.delete(handler); // 返回取消订阅函数
  }

  private handleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      this.notifyError('连接已断开，请刷新页面');
      return;
    }
    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts);
    setTimeout(() => {
      this.reconnectAttempts++;
      this.connect(this.ws!.url);
    }, delay);
  }

  private requestResync() {
    // 通知服务端从 lastSequence+1 开始重发，或请求全量快照
    this.ws?.send(JSON.stringify({
      type: 'resync',
      fromSequence: this.lastSequence + 1,
    }));
  }
}

// ==================== AssetStore（Zustand） ====================
import { create } from 'zustand';
import { immer } from 'zustand/middleware/immer';

interface AssetState {
  assets: Record<string, {
    type: string;
    value: unknown;
    streamingMeta: StreamingMeta;
  }>;
  applyDelta: (assetId: string, assetType: string, delta: unknown) => void;
  setComplete: (assetId: string, fullValue: unknown) => void;
}

const useAssetStore = create<AssetState>()(
  immer((set) => ({
    assets: {},

    applyDelta: (assetId, assetType, delta) => {
      set((state) => {
        if (!state.assets[assetId]) {
          state.assets[assetId] = {
            type: assetType,
            value: getInitialValue(assetType), // 根据类型给初始值
            streamingMeta: { isStreaming: true, isFinal: false },
          };
        }

        const asset = state.assets[assetId];
        // 根据资产类型选择合并策略
        asset.value = mergeDelta(assetType, asset.value, delta);
        asset.streamingMeta.isStreaming = true;
        asset.streamingMeta.isFinal = false;
      });
    },

    setComplete: (assetId, fullValue) => {
      set((state) => {
        if (state.assets[assetId]) {
          state.assets[assetId].value = fullValue;
          state.assets[assetId].streamingMeta = {
            isStreaming: false,
            isFinal: true,
          };
        }
      });
    },
  }))
);

// 合并策略
function mergeDelta(assetType: string, current: unknown, delta: unknown): unknown {
  switch (assetType) {
    case 'code-editor':
      // 代码编辑器：字符串追加
      return (current as string) + (delta as string);

    case 'data-table':
      // 数据表：追加行
      const table = current as DataTableValue;
      const newRows = delta as Record<string, unknown>[];
      return { ...table, rows: [...table.rows, ...newRows] };

    default:
      // 默认：深合并
      return deepMerge(current, delta);
  }
}

// ==================== React 连接层 ====================
// 在应用根部初始化
function useSocketInit() {
  const applyDelta = useAssetStore(s => s.applyDelta);
  const setComplete = useAssetStore(s => s.setComplete);

  useEffect(() => {
    const socket = new SocketManager();
    socket.connect('wss://...');

    const unsub1 = socket.on('asset_delta', (payload) => {
      applyDelta(payload.assetId, payload.assetType, payload.delta);
    });

    const unsub2 = socket.on('asset_complete', (payload) => {
      setComplete(payload.assetId, payload.fullValue);
    });

    return () => { unsub1(); unsub2(); socket.disconnect(); };
  }, []);
}

// 组件按需订阅（精准 selector，避免无关 re-render）
function AssetPanel({ assetId }: { assetId: string }) {
  const asset = useAssetStore(
    useCallback(s => s.assets[assetId], [assetId])
  );

  if (!asset) return <Skeleton />;

  const Component = registry.get(asset.type); // 从注册表获取组件
  return (
    <ErrorBoundary fallback={<ErrorCard />}>
      <Component
        assetId={assetId}
        assetType={asset.type}
        value={asset.value}
        mode={asset.streamingMeta.isStreaming ? 'streaming' : 'readonly'}
        streamingMeta={asset.streamingMeta}
      />
    </ErrorBoundary>
  );
}
```

**追问答案 — 丢包处理：**

```
三级容错策略：

1. 检测层：通过 sequence 序号检测缺口
2. 恢复层：
   - 缺口 ≤ 10条：发送 resync 请求，服务端重发缺失的 delta
   - 缺口 > 10条：请求该 asset 的全量快照（snapshot）
3. 降级层：
   - 如果 resync 也失败，标记该 asset 为 stale 状态
   - 显示"数据可能不完整，点击刷新"的提示
   - 用户点击后请求 HTTP API 获取最新全量数据
```

**追问答案 — 200条/秒 chat_token 消息优化：**

```typescript
// 方案：微批处理（Micro-batching）
class TokenBatcher {
  private buffer: string[] = [];
  private rafId: number | null = null;
  private callback: (tokens: string) => void;

  constructor(callback: (tokens: string) => void) {
    this.callback = callback;
  }

  push(token: string) {
    this.buffer.push(token);

    // 用 rAF 合并：一帧（~16ms）内的所有 token 合成一次更新
    if (this.rafId === null) {
      this.rafId = requestAnimationFrame(() => {
        const batch = this.buffer.join('');
        this.buffer = [];
        this.rafId = null;
        this.callback(batch); // 一次 setState 而不是 200 次
      });
    }
  }
}

// 使用
const batcher = new TokenBatcher((batchedTokens) => {
  chatStore.appendTokens(batchedTokens);
});

socket.on('chat_token', (payload) => {
  batcher.push(payload.token);
});
```

### 评分要点

```
60分：能画出基本数据流，知道用 WebSocket + 状态管理
70分：设计了消息分发机制，知道按 assetId 隔离状态
80分：Zustand selector 精准订阅，mergeDelta 按类型区分
85分：丢包检测 + 重连策略讲得清楚
90分：微批处理优化讲得出来，理解 rAF 合并的原理
95分：能讲出 Immer structural sharing 的好处，以及三级容错策略
```

---

## 第4题：JSONRenderer 动态渲染（15 min）

### 题面

> 后端返回一段 JSON 配置，前端需要根据配置渲染出对应的组件：

```json
{
  "type": "layout-grid",
  "props": { "columns": 2, "gap": 16 },
  "children": [
    {
      "type": "code-editor",
      "props": { "assetId": "asset-001", "assetType": "code-editor" }
    },
    {
      "type": "data-table",
      "props": { "assetId": "asset-002", "assetType": "data-table" }
    },
    {
      "type": "custom-chart",
      "props": { "assetId": "asset-003", "config": { "chartType": "bar" } }
    }
  ]
}
```

**请设计：**
1. `ComponentRegistry`（组件注册表）的完整 API
2. `JSONRenderer` 的递归渲染实现
3. 如何支持用户注册自定义组件（如 `custom-chart`）覆盖或扩展
4. 如何在某个子组件崩溃时不影响其他组件

---

### 标准答案

```typescript
// ==================== 类型定义 ====================

/** JSON Schema 节点 */
interface SchemaNode {
  type: string;
  props?: Record<string, unknown>;
  children?: SchemaNode[];
}

/** 组件注册条目 */
interface RegistryEntry<P = any> {
  component: React.ComponentType<P> | React.LazyExoticComponent<React.ComponentType<P>>;
  /** 可选的 props 校验函数 */
  validateProps?: (props: unknown) => boolean;
}

// ==================== ComponentRegistry ====================

class ComponentRegistry {
  /** 内置组件（低优先级） */
  private builtinMap = new Map<string, RegistryEntry>();
  /** 用户自定义组件（高优先级） */
  private customMap = new Map<string, RegistryEntry>();

  /**
   * 注册内置组件（SDK 内部调用）
   */
  registerBuiltin<P extends AssetComponentProps>(
    type: string,
    component: React.ComponentType<P>,
    validateProps?: (props: unknown) => boolean
  ): void {
    this.builtinMap.set(type, { component, validateProps });
  }

  /**
   * 注册用户自定义组件（应用层调用，优先级高于内置）
   */
  register<P = any>(
    type: string,
    component: React.ComponentType<P> | (() => Promise<{ default: React.ComponentType<P> }>),
    options?: { validateProps?: (props: unknown) => boolean }
  ): () => void {
    const entry: RegistryEntry = {
      component: typeof component === 'function' && !(component as any).$$typeof
        ? React.lazy(component as () => Promise<{ default: React.ComponentType<P> }>)
        : component as React.ComponentType<P>,
      validateProps: options?.validateProps,
    };
    this.customMap.set(type, entry);

    // 返回取消注册函数
    return () => this.customMap.delete(type);
  }

  /**
   * 获取组件：自定义 > 内置 > Fallback
   */
  get(type: string): RegistryEntry {
    return (
      this.customMap.get(type) ??
      this.builtinMap.get(type) ??
      { component: UnknownComponentFallback }
    );
  }

  /**
   * 检查是否已注册
   */
  has(type: string): boolean {
    return this.customMap.has(type) || this.builtinMap.has(type);
  }
}

// 全局单例
export const registry = new ComponentRegistry();

// 内置注册
registry.registerBuiltin('code-editor', CodeEditor);
registry.registerBuiltin('data-table', DataTable);
registry.registerBuiltin('layout-grid', LayoutGrid);

// Fallback 组件
const UnknownComponentFallback: React.FC<{ type?: string }> = ({ type }) => (
  <div className="unknown-component">
    ⚠️ Unknown component type: <code>{type}</code>
  </div>
);

// ==================== JSONRenderer ====================

interface JSONRendererProps {
  schema: SchemaNode;
  /** 允许在渲染层注入额外的上下文 */
  context?: Record<string, unknown>;
}

const JSONRenderer: React.FC<JSONRendererProps> = ({ schema, context }) => {
  return <SchemaNodeRenderer node={schema} context={context} />;
};

/** 递归渲染单个节点 */
const SchemaNodeRenderer: React.FC<{
  node: SchemaNode;
  context?: Record<string, unknown>;
}> = React.memo(({ node, context }) => {
  const { type, props = {}, children } = node;
  const entry = registry.get(type);
  const Component = entry.component;

  // 如果是 lazy 组件，需要 Suspense 包裹
  const isLazy = (Component as any)._status !== undefined || (Component as any).$$typeof === Symbol.for('react.lazy');

  // 递归渲染 children
  const renderedChildren = children?.map((child, index) => (
    <SchemaNodeRenderer key={`${child.type}-${index}`} node={child} context={context} />
  ));

  const element = (
    <Component {...props} {...context} type={type}>
      {renderedChildren}
    </Component>
  );

  // ErrorBoundary 隔离：单个组件崩溃不影响全局
  return (
    <ErrorBoundary
      fallback={
        <div className="component-error">
          ❌ "{type}" 渲染出错
          <button onClick={() => window.location.reload()}>刷新</button>
        </div>
      }
      onError={(error) => {
        // 上报错误监控
        reportError({ componentType: type, error, props });
      }}
    >
      {isLazy ? (
        <Suspense fallback={<Skeleton />}>
          {element}
        </Suspense>
      ) : (
        element
      )}
    </ErrorBoundary>
  );
});

// ==================== ErrorBoundary 实现 ====================

interface ErrorBoundaryProps {
  children: React.ReactNode;
  fallback: React.ReactNode;
  onError?: (error: Error, errorInfo: React.ErrorInfo) => void;
}

class ErrorBoundary extends React.Component<
  ErrorBoundaryProps,
  { hasError: boolean; error: Error | null }
> {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    this.props.onError?.(error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    return this.props.children;
  }
}

// ==================== 应用层使用 ====================

// 用户注册自定义组件
registry.register('custom-chart', () => import('./MyCustomChart'));

// 渲染
function App() {
  const schema = useAssetStore(s => s.layoutSchema);
  return <JSONRenderer schema={schema} />;
}
```

### 评分要点

```
60分：能实现基本的 type → component 映射 + 递归渲染
70分：有注册/获取的优先级机制，支持用户覆盖
80分：支持 React.lazy 异步加载 + Suspense
85分：每个节点有 ErrorBoundary 隔离
90分：React.memo 避免无关节点重渲染，key 策略正确
95分：有 validateProps 校验、错误上报、取消注册机制
```

---

## 第5题：Tree-shaking 与按需加载（10 min）

### 题面

> `@ai-workbench/widgets` 包内置了 20 个组件。用户在应用中可能只用了 3 个。

**Q1**: 如何确保没用到的 17 个组件不会被打包进最终产物？从包的构建配置和导出方式两个角度回答。

**Q2**: JSONRenderer 是根据 JSON 的 `type` 字段动态查找组件的，这天然和 tree-shaking 矛盾。你怎么解决？

**Q3**: 如果把 `lodash` 换成 `lodash-es`，tree-shaking 效果会有什么变化？为什么？

---

### 标准答案

**Q1 答案：**

**构建配置层面：**

```typescript
// tsup.config.ts
export default defineConfig({
  entry: {
    index: 'src/index.ts',
    // 每个组件单独入口（支持深路径导入）
    'code-editor': 'src/code-editor/index.ts',
    'data-table': 'src/data-table/index.ts',
    // ...
  },
  format: ['esm', 'cjs'],        // 同时输出 ESM 和 CJS
  treeshake: true,
  splitting: true,                 // ESM 代码分割
  dts: true,                       // 生成类型声明
  external: ['react', 'react-dom'], // 不打包 peer deps
});
```

**package.json 层面：**

```json
{
  "name": "@ai-workbench/widgets",
  "sideEffects": false,
  "module": "dist/index.mjs",
  "main": "dist/index.js",
  "types": "dist/index.d.ts",
  "exports": {
    ".": {
      "import": "./dist/index.mjs",
      "require": "./dist/index.js",
      "types": "./dist/index.d.ts"
    },
    "./code-editor": {
      "import": "./dist/code-editor.

## 来自你的消息:
继续


## 来自 BrainMaker 的消息:
# AI Workbench 架构 — 资深前端工程师面试题（续2）

---

## 第2题（续完）

### 标准答案（续）

```typescript
// ==================== 使用示例 ====================

// CodeEditor 的 value 类型
interface CodeEditorValue {
  language: string;
  code: string;
}

// DataTable 的 value 类型
interface DataTableValue {
  columns: { key: string; title: string; dataType: 'string' | 'number' }[];
  rows: Record<string, unknown>[];
}

// 具体组件定义
const CodeEditor: React.FC<AssetComponentProps<CodeEditorValue>> = (props) => {
  // TypeScript 会根据 mode 自动收窄类型
  if (props.mode === 'readonly') {
    // 这里 props.onChange 是 never，访问会报错 ✅
    return <pre>{props.value.code}</pre>;
  }
  if (props.mode === 'streaming') {
    // 这里 props.streamingMeta 一定存在 ✅
    return (
      <div>
        <pre>{props.value.code}</pre>
        {props.streamingMeta.isStreaming && <Spinner />}
      </div>
    );
  }
  // mode === 'edit'
  // 这里 props.onChange 一定存在 ✅
  return <MonacoEditor value={props.value.code} onChange={...} />;
};

// ==================== 组件注册时的类型约束 ====================

/** 注册表要求：注册的组件必须符合 AssetComponentProps 契约 */
type AssetComponent<V = any> = React.ComponentType<AssetComponentProps<V>>;

// 注册一个不符合契约的组件 → 编译期报错 ✅
// registry.register('bad', (props: { foo: string }) => <div/>); // ❌ Type Error
```

### 追问1 答案：onChange 传完整值 vs 差量（delta）

| 维度 | 全量（newValue） | 差量（delta） |
|------|-----------------|--------------|
| **实现复杂度** | 低，直接 `setState(newValue)` | 高，需要定义 delta 格式、apply 逻辑 |
| **网络传输** | 大对象时浪费带宽 | 省带宽，适合协同编辑 |
| **可预测性** | 高，任何时刻 value 就是最新状态 | 低，需要保证 delta 顺序和幂等性 |
| **撤销/重做** | 需要额外维护 history 栈 | 天然支持（delta 就是操作记录） |
| **适用场景** | 表单类、配置类组件 | 富文本、代码编辑器、协同场景 |

**推荐方案**：对外统一暴露全量 `onChange(newValue)`，内部高频组件（如 CodeEditor）可以在组件内部用 delta 优化，但对外的契约保持简单。如果未来有协同编辑需求，再在 socket 层增加 delta 协议。

### 追问2 答案：流式模式下避免全量重渲染

```typescript
// 方案1：useRef + 命令式更新（推荐用于 Monaco Editor 等）
const CodeEditorStreaming: React.FC<AssetComponentProps<CodeEditorValue>> = (props) => {
  const editorRef = useRef<monaco.editor.IStandaloneCodeEditor>(null);
  const prevValueRef = useRef<string>('');

  useEffect(() => {
    if (!editorRef.current) return;
    const editor = editorRef.current;
    const model = editor.getModel();
    if (!model) return;

    const newCode = props.value.code;
    const prevCode = prevValueRef.current;

    // 关键：只插入增量部分，不触发 React 重渲染
    if (newCode.startsWith(prevCode)) {
      const delta = newCode.slice(prevCode.length);
      const endPosition = model.getPositionAt(prevCode.length);
      model.pushEditOperations(
        [],
        [{
          range: new monaco.Range(
            endPosition.lineNumber,
            endPosition.column,
            endPosition.lineNumber,
            endPosition.column
          ),
          text: delta,
        }],
        () => null
      );
    } else {
      // fallback：全量替换
      model.setValue(newCode);
    }
    prevValueRef.current = newCode;
  }, [props.value.code]);

  return <div ref={containerRef} />;  // Monaco 挂载点，不受 React 重渲染影响
};

// 方案2：状态分层，把 streaming value 放在 zustand 的 transient 更新里
// 避免触发 React 组件树的 reconciliation
const useStreamingValue = (assetId: string) => {
  // 用 subscribe + getState 而不是 useStore
  // 这样 store 变化不会触发组件 rerender
  const storeRef = useRef(useAssetStore.getState());
  
  useEffect(() => {
    const unsub = useAssetStore.subscribe((state) => {
      storeRef.current = state;
      // 命令式地更新 DOM / editor
      updateEditorImperatively(state.assets[assetId].value);
    });
    return unsub;
  }, [assetId]);
};
```

**考察点总结：**
```
✅ 可辨识联合（Discriminated Union）的正确使用
✅ never 类型用于"禁止"某个字段
✅ 泛型约束在组件契约中的应用
✅ 流式场景的性能直觉（跳出 React 的声明式范式，用命令式优化）
✅ 能否区分"对外 API 简洁性"与"内部实现复杂性"
```

---

## 第3题：Socket 实时数据流设计（15 min）

### 题面

> 当 Agent 执行任务时，后端通过 WebSocket 持续推送数据。推送的数据有两类：
> 1. **聊天消息**：流式文本（一个字一个字地推过来）
> 2. **资产数据**：结构化数据（代码、表格、图表配置等），可能分多次推送
>
> 一次 Agent 回复可能同时产生聊天消息和多个资产。

**Q1**: 请设计 WebSocket 的消息协议格式（前后端之间的数据契约）。

**Q2**: 前端收到 Socket 消息后，如何分发到不同的 UI 区域（聊天面板 vs 资产面板）？请设计状态管理方案。

**Q3**: 如果用户网络断开又恢复，如何保证数据不丢失？

---

### 标准答案

**Q1 答案：WebSocket 消息协议设计**

```typescript
/** ============ 基础消息信封 ============ */
interface WSMessage<T = unknown> {
  /** 消息唯一 ID（用于去重和确认） */
  id: string;
  /** 关联的会话/任务 ID */
  sessionId: string;
  /** 消息类型 */
  type: WSMessageType;
  /** 时间戳 */
  timestamp: number;
  /** 业务数据 */
  payload: T;
}

type WSMessageType =
  | 'chat.delta'        // 聊天文本增量
  | 'chat.complete'     // 聊天文本完成
  | 'asset.delta'       // 资产数据增量
  | 'asset.complete'    // 资产数据完成
  | 'asset.error'       // 资产生成失败
  | 'task.status'       // 任务状态变更（running/completed/failed）
  | 'heartbeat'         // 心跳
  | 'ack';              // 确认

/** ============ 各类型的 Payload ============ */

// 聊天增量
interface ChatDeltaPayload {
  /** 本次消息的 ID（一次完整回复的 ID） */
  messageId: string;
  /** 增量文本 */
  delta: string;
  /** 当前消息的序列号（用于排序和补缺） */
  seq: number;
}

// 资产增量
interface AssetDeltaPayload {
  /** 资产唯一 ID */
  assetId: string;
  /** 资产类型 */
  assetType: string; // 'code-editor' | 'data-table' | 'chart' | ...
  /** 增量数据（不同类型格式不同） */
  delta: unknown;
  /** 序列号 */
  seq: number;
  /** 关联的聊天消息 ID（用于在聊天中显示资产引用卡片） */
  relatedMessageId: string;
}

// 资产完成
interface AssetCompletePayload {
  assetId: string;
  assetType: string;
  /** 完整的最终数据（用于校验/兜底） */
  fullValue: unknown;
  relatedMessageId: string;
}
```

**Q2 答案：状态管理 + 消息分发**

```typescript
// ==================== 架构分层 ====================
//
//  WebSocket ──→ MessageDispatcher ──→ ChatStore (zustand)
//                      │                      
//                      └──→ AssetStore (zustand)
//                      │
//                      └──→ TaskStore (zustand)

// ==================== Socket Manager（@ai-workbench/socket 包） ====================

class SocketManager {
  private ws: WebSocket | null = null;
  private listeners = new Map<WSMessageType, Set<(msg: WSMessage) => void>>();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private lastSeq = new Map<string, number>(); // assetId/messageId → 最后序列号

  connect(url: string) {
    this.ws = new WebSocket(url);
    
    this.ws.onmessage = (event) => {
      const msg: WSMessage = JSON.parse(event.data);
      
      // 1. 心跳处理
      if (msg.type === 'heartbeat') {
        this.send({ type: 'heartbeat', payload: null });
        return;
      }
      
      // 2. 去重（基于 msg.id）
      if (this.isDuplicate(msg.id)) return;
      this.markProcessed(msg.id);
      
      // 3. 分发给对应的 listener
      const handlers = this.listeners.get(msg.type);
      handlers?.forEach(handler => handler(msg));
    };

    this.ws.onclose = () => this.handleReconnect();
  }

  /** 订阅特定类型的消息 */
  on<T>(type: WSMessageType, handler: (msg: WSMessage<T>) => void): () => void {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, new Set());
    }
    this.listeners.get(type)!.add(handler as any);
    return () => this.listeners.get(type)!.delete(handler as any);
  }

  private handleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) return;
    const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
    setTimeout(() => {
      this.reconnectAttempts++;
      this.connect(this.url);
    }, delay);
  }
}

// ==================== React 集成层 ====================

// ChatStore
const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  streamingMessageId: null,

  // 在应用初始化时调用
  subscribeToSocket(socket: SocketManager) {
    socket.on<ChatDeltaPayload>('chat.delta', (msg) => {
      set(state => {
        const messages = [...state.messages];
        const existing = messages.find(m => m.id === msg.payload.messageId);
        if (existing) {
          existing.content += msg.payload.delta;
        } else {
          messages.push({
            id: msg.payload.messageId,
            content: msg.payload.delta,
            role: 'assistant',
          });
        }
        return { messages, streamingMessageId: msg.payload.messageId };
      });
    });

    socket.on('chat.complete', (msg) => {
      set({ streamingMessageId: null });
    });
  },
}));

// AssetStore
const useAssetStore = create<AssetState>((set, get) => ({
  assets: {}, // Record<assetId, Asset>
  
  subscribeToSocket(socket: SocketManager) {
    socket.on<AssetDeltaPayload>('asset.delta', (msg) => {
      const { assetId, assetType, delta, seq } = msg.payload;
      set(state => {
        const asset = state.assets[assetId] || {
          id: assetId,
          type: assetType,
          value: getInitialValue(assetType),
          streamingMeta: { isStreaming: true, isFinal: false },
        };
        return {
          assets: {
            ...state.assets,
            [assetId]: {
              ...asset,
              value: applyDelta(asset.value, delta, assetType),
              streamingMeta: { isStreaming: true, isFinal: false },
            },
          },
        };
      });
    });

    socket.on<AssetCompletePayload>('asset.complete', (msg) => {
      const { assetId, fullValue } = msg.payload;
      set(state => ({
        assets: {
          ...state.assets,
          [assetId]: {
            ...state.assets[assetId],
            value: fullValue, // 用完整值校正
            streamingMeta: { isStreaming: false, isFinal: true },
          },
        },
      }));
    });
  },
}));
```

**Q3 答案：断线重连 + 数据补偿**

```typescript
// 三层保障策略：

// 1️⃣ 客户端记录最后收到的序列号
// 重连时发送 resume 请求，服务端从断点开始重放
handleReconnect() {
  this.connect(this.url);
  this.ws.onopen = () => {
    this.send({
      type: 'resume',
      payload: {
        sessionId: this.sessionId,
        // 每个流的最后 seq
        lastSeqs: Object.fromEntries(this.lastSeq),
      },
    });
  };
}

// 2️⃣ 服务端在 asset.complete 时发送完整数据（fullValue）
// 即使中间丢了 delta，最终也能校正

// 3️⃣ 客户端校验
// 收到 complete 后，对比自己拼接的值和 fullValue
// 如果不一致，以 fullValue 为准
socket.on<AssetCompletePayload>('asset.complete', (msg) => {
  const localValue = get().assets[msg.payload.assetId]?.value;
  const serverValue = msg.payload.fullValue;
  
  if (!deepEqual(localValue, serverValue)) {
    console.warn('数据不一致，使用服务端数据校正');
    // 上报到监控系统
    reportInconsistency(msg.payload.assetId, localValue, serverValue);
  }
  
  // 无论如何都用 fullValue 覆盖
  set(state => ({
    assets: {
      ...state.assets,
      [msg.payload.assetId]: {
        ...state.assets[msg.payload.assetId],
        value: serverValue,
        streamingMeta: { isStreaming: false, isFinal: true },
      },
    },
  }));
});
```

**考察点总结：**
```
✅ WebSocket 协议设计经验（消息信封、类型枚举、序列号）
✅ 消息分发架构（发布-订阅 vs 直接调用）
✅ 状态管理选型和实现（zustand 的使用细节）
✅ 断线重连策略（指数退避、序列号续传、最终一致性）
✅ 增量拼接 + 最终校正的双重保障思维
```

---

## 第4题：JSONRenderer 动态渲染（15 min）

### 题面

> `@ai-workbench/json-renderer` 的核心能力是：接收一段 JSON 配置，动态渲染出对应的资产组件。同时要支持用户注册自定义组件来扩展或覆盖内置组件。

```json
{
  "type": "code-editor",
  "assetId": "asset-001",
  "props": {
    "value": { "language": "python", "code": "print('hello')" },
    "mode": "readonly"
  }
}
```

**Q1**: 请设计 ComponentRegistry 的完整 API 和实现。

**Q2**: 如果用户注册的组件渲染时崩溃了，如何保护整个页面？

**Q3**: 如何支持异步组件（lazy loading）？

---

### 标准答案

**Q1 答案：**

```typescript
// ==================== Registry API ====================

type AssetComponent<V = any> = React.ComponentType<AssetComponentProps<V>>;

interface RegistryEntry {
  component: AssetComponent | React.LazyExoticComponent<AssetComponent>;
  /** 优先级：user > builtin */
  source: 'builtin' | 'user';
}

class ComponentRegistry {
  private registry = new Map<string, RegistryEntry>();

  /** 注册内置组件 */
  registerBuiltin<V>(type: string, component: AssetComponent<V>): void {
    // 不覆盖已有的 user 注册
    if (this.registry.get(type)?.source === 'user') return;
    this.registry.set(type, { component, source: 'builtin' });
  }

  /** 用户注册自定义组件（优先级高于内置） */
  register<V>(type: string, component: AssetComponent<V>): void {
    this.registry.set(type, { component, source: 'user' });
  }

  /** 注册异步组件 */
  registerLazy(type: string, loader: () => Promise<{ default: AssetComponent }>): void {
    const LazyComponent = React.lazy(loader);
    this.registry.set(type, { component: LazyComponent, source: 'user' });
  }

  /** 获取组件 */
  get(type: string): AssetComponent | React.LazyExoticComponent<AssetComponent> | null {
    return this.registry.get(type)?.component ?? null;
  }

  /** 检查是否已注册 */
  has(type: string): boolean {
    return this.registry.has(type);
  }

  /** 获取所有已注册类型 */
  getRegisteredTypes(): string[] {
    return Array.from(this.registry.keys());
  }
}

// 单例 + React Context 双轨
const defaultRegistry = new ComponentRegistry();

const RegistryContext = React.createContext<ComponentRegistry>(defaultRegistry);

/** Provider：允许不同的子树使用不同的 Registry */
const RegistryProvider: React.FC<{
  registry: ComponentRegistry;
  children: React.ReactNode;
}> = ({ registry, children }) => (
  <RegistryContext.Provider value={registry}>
    {children}
  </RegistryContext.Provider>
);

/** Hook */
const useRegistry = () => React.useContext(RegistryContext);
```

**Q2 + Q3 答案：JSONRenderer 核心实现**

```typescript
// ==================== Fallback 组件 ====================

const UnknownAsset: React.FC<{ type: string }> = ({ type }) => (
  <div className="unknown-asset">
    <WarningIcon />
    <span>未知的资产类型: {type}</span>
    <span>请检查是否已注册对应的组件</span>
  </div>
);

const ErrorFallback: React.FC<{
  error: Error;
  assetType: string;
  assetId: string;
  resetErrorBoundary: () => void;
}> = ({ error, assetType, assetId, resetErrorBoundary }) => (
  <div className="asset-error">
    <ErrorIcon />
    <span>组件 [{assetType}] 渲染失败</span>
    <details>
      <summary>错误详情</summary>
      <pre>{error.message}</pre>
    </details>
    <button onClick={resetErrorBoundary}>重试</button>
  </div>
);

// ==================== 核心 Renderer ====================

interface AssetSchema {
  type: string;
  assetId: string;
  props: Record<string, unknown>;
}

const JSONRenderer: React.FC<{ schema: AssetSchema }> = ({ schema }) => {
  const registry = useRegistry();
  const Component = registry.get(schema.type);

  if (!Component) {
    return <UnknownAsset type={schema.type} />;
  }

  return (
    // 层1：Error Boundary — 捕获渲染崩溃
    <ErrorBoundary
      fallbackRender={({ error, resetErrorBoundary }) => (
        <ErrorFallback
          error={error}
          assetType={schema.type}
          assetId={schema.assetId}
          resetErrorBoundary={resetErrorBoundary}
        />
      )}
      // 当 assetId 变化时重置 error boundary
      resetKeys={[schema.assetId]}
      onError={(error) => {
        // 上报监控
        reportError({
          type: 'ASSET_RENDER_ERROR',
          assetType: schema.type,
          assetId: schema.assetId,
          error,
        });
      }}
    >
      {/* 层2：Suspense — 处理异步组件加载 */}
      <React.Suspense
        fallback={
          <AssetSkeleton type={schema.type} />
        }
      >
        {/* 层3：实际渲染 */}
        <Component
          assetId={schema.assetId}
          assetType={schema.type}
          {...schema.props}
        />
      </React.Suspense>
    </ErrorBoundary>
  );
};

// ==================== 多资产渲染 ====================

const AssetPanel: React.FC<{ schemas: AssetSchema[] }> = ({ schemas }) => {
  return (
    <div className="asset-panel">
      {schemas.map(schema => (
        // 每个资产独立包裹 ErrorBoundary，一个崩溃不影响其他
        <JSONRenderer key={schema.assetId} schema={schema} />
      ))}
    </div>
  );
};
```

**考察点总结：**
```
✅ 注册表模式的设计（优先级、覆盖策略）
✅ ErrorBoundary 的实战运用（不只是知道概念，要会设计 fallback 和 resetKeys）
✅ React.lazy + Suspense 与 ErrorBoundary 的配合
✅ 单例 vs Context 的取舍（为什么提供两种方式）
✅ 防御性编程思维（未知类型 fallback、错误上报）
```

---

## 第5题：Tree-shaking 与按需加载（10 min）

### 题面

> `@ai-workbench/widgets` 包含 20+ 个资产组件，但用户可能只用到其中 3 个。

**Q1**: 如何做到没引用的组件不被打包？

**Q2**: 这和 ComponentRegistry 的动态注册本质上是矛盾的，你怎么解决？

---

### 标准答案

**Q1 答案：**

```typescript
// ==================== 包的导出设计 ====================

// ❌ 错误：桶文件（barrel file）导出一切
// src/index.ts
export * from './CodeEditor';
export * from './DataTable';
export * from './Chart';
// → 只要 import 了 index，所有组件都被打包

// ✅ 正确方案1：package.json 的 exports 字段（subpath exports）
{
  "name": "@ai-workbench/widgets",
  "exports": {
    ".": {
      "import": "./dist/index.mjs",    // 只导出类型和 registry 工具
      "types": "./dist/index.d.ts"
    },
    "./code-editor": {
      "import": "./dist/code-editor.mjs",
      "types": "./dist/code-editor.d.ts"
    },
    "./data-table": {
      "import": "./dist/data-table.mjs",
      "types": "./dist/data-table.d.ts"
    }
  },
  "sideEffects": false    // 告诉打包工具：所有模块都没有副作用
}

// 用户使用：
import { CodeEditor } from '@ai-workbench/widgets/code-editor';
import { DataTable } from '@ai-workbench/widgets/data-table';
// → 只打包这两个组件 ✅

// ✅ 正确方案2：主入口只导出类型，组件全部走子路径
// src/index.ts — 只导出类型和工具
export type { AssetComponentProps } from './types';
export { ComponentRegistry } from './registry';
// 不导出任何具体组件！
```

**Q2 答案：动态注册 vs Tree-shaking 的矛盾解决**

```typescript
// 核心矛盾：
// - Tree-shaking 需要静态分析（编译期确定引用关系）
// - Registry 是运行时动态注册（无法静态分析）

// ==================== 解决方案：预设(Presets) ====================

// 方案：提供预设包，用户显式选择要用哪些组件

// preset-all.ts — 全量注册（不在乎体积的用户用这个）
import { CodeEditor } from './code-editor';
import { DataTable } from './data-table';
import { Chart } from './chart';
// ... 全部 20+ 组件

export function registerAll(registry: ComponentRegistry) {
  registry.registerBuiltin('code-editor', CodeEditor);
  registry.registerBuiltin('data-table', DataTable);
  registry.registerBuiltin('chart', Chart);
  // ...
}

// preset-lite.ts — 轻量版（只包含最常用的 5 个）
import { CodeEditor } from './code-editor';
import { DataTable } from './data-table';

export function registerLite(registry: ComponentRegistry) {
  registry.registerBuiltin('code-editor', CodeEditor);
  registry.registerBuiltin('data-table', DataTable);
}

// preset-lazy.ts — 全量但懒加载（推荐方案）
export function registerAllLazy(registry: ComponentRegistry) {
  registry.registerLazy('code-editor', () => import('./code-editor'));
  registry.registerLazy('data-table', () => import('./data-table'));
  registry.registerLazy('chart', () => import('./chart'));
  // → 所有组件都是动态 import
  // → 打包时每个组件是独立 chunk
  // → 只有 JSON 里引用到的类型才会被加载
}

// ==================== 用户使用 ====================

import { registerAllLazy } from '@ai-workbench/widgets/preset-lazy';
import { defaultRegistry } from '@ai-workbench/json-renderer';

// 注册所有组件（但实际只有用到的才会被加载）
registerAllLazy(defaultRegistry);
```

**考察点总结：**
```
✅ 对 tree-shaking 原理的理解（ESM 静态分析、sideEffects 字段）
✅ package.json exports (subpath exports) 的实战经验
✅ 桶文件（barrel file）的性能陷阱
✅ 动态 import 和 code splitting 的实际运用
✅ "矛盾问题"的折中思维（没有完美方案，关键是 trade-off 分析）
```

---

## 第6题：性能优化场景题（10 min）

### 题面

> 场景：Agent 正在生成一个包含 10,000 行的 DataTable。后端通过 Socket 每 100ms 推送一批新行（约 50 行/次）。前端需要实时展示这个表格的增长过程。

**现象**：表格行数到 3,000 时页面开始卡顿，到 5,000 时几乎无法交互。

**Q1**: 分析性能瓶颈可能出在哪些环节。

**Q2**: 给出你的优化方案（至少 3 个层次）。

---

### 标准答案

**Q1 性能瓶颈分析：**

```
瓶颈链路：

Socket 消息 → zustand setState → React re-render → DOM 更新
      ↓              ↓                ↓              ↓
  每100ms推送    每次都创建新数组    组件树重新diff    10000个DOM节点
  频率过高      不可变更新开销大   所有行都re-render   浏览器layout/paint
```

具体瓶颈点：

| 层级 | 瓶颈 | 原因 |
|------|------|------|
| **

## 来自你的消息:
请先简要列举这过程中所有可考察的点，Monorepo做这些开源级别项目的考察点


## 来自 BrainMaker 的消息:
# Monorepo 开源级别项目考察点全景图

---

## 一、包划分与架构设计

| 考察点 | 具体问题方向 |
|--------|-------------|
| **拆包粒度决策** | 什么时候该拆、什么时候不该拆？过度拆分的代价是什么？ |
| **关注点分离原则** | 纯类型包 vs 运行时包 vs 有副作用的包，如何界定边界？ |
| **依赖方向设计** | 单向无环（DAG）原则、依赖反转在包级别的应用 |
| **循环依赖识别与解决** | 如何检测？`madge`、Turborepo 拓扑排序失败的表现？ |
| **公共包的职责边界** | `shared` 包会不会沦为"垃圾桶"？如何防止？ |
| **跨框架复用设计** | 核心逻辑层（如 socket）是否与 React 解耦？Headless 思想 |

---

## 二、工具链选型

| 考察点 | 具体问题方向 |
|--------|-------------|
| **包管理器对比** | pnpm vs yarn workspaces vs npm workspaces，各自的 `node_modules` 结构差异 |
| **幽灵依赖（Phantom Dependencies）** | pnpm 如何通过硬链接 + 符号链接避免？yarn PnP 的方案？ |
| **任务编排引擎** | Turborepo vs Nx vs Lerna，增量构建、远程缓存、拓扑感知并行 |
| **构建工具选型** | tsup / unbuild / Rollup / esbuild / Vite lib mode 各自适用场景 |
| **双格式输出** | 同时输出 ESM + CJS 的必要性、`exports` 字段配置、条件导出 |
| **版本管理与发布** | Changesets vs Lerna version，独立版本 vs 统一版本策略 |

---

## 三、TypeScript 工程化

| 考察点 | 具体问题方向 |
|--------|-------------|
| **Project References** | `tsconfig.json` 的 `references` + `composite`，增量编译原理 |
| **路径别名与包引用** | 开发时用 `@ai-workbench/shared` 引用，是走编译产物还是走源码？ |
| **类型导出策略** | `.d.ts` 生成方式、`typesVersions` 字段、`exports` 中的 `types` 条件 |
| **严格模式统一** | 根 `tsconfig.base.json` 统一严格配置，子包继承 |
| **类型包与运行时包分离** | 某些包可以是纯类型包（零运行时），`package.json` 中 `types` only |

---

## 四、依赖管理深水区

| 考察点 | 具体问题方向 |
|--------|-------------|
| **内部依赖声明** | `workspace:*` 协议，发布时如何替换为真实版本号？ |
| **peerDependencies 策略** | React 应该放 `dependencies` 还是 `peerDependencies`？为什么？ |
| **依赖提升（Hoisting）** | 哪些依赖该提升到根目录？哪些不该？`shamefully-hoist` 的代价 |
| **版本一致性** | 如何保证所有包用同一版本的 React / TypeScript？`syncpack` / `manypkg` |
| **外部依赖 externalize** | 构建组件库时哪些依赖必须 external？忘记 external 会怎样？ |

---

## 五、构建与产物

| 考察点 | 具体问题方向 |
|--------|-------------|
| **构建顺序** | 拓扑排序确保 `shared` 先于 `socket` 先于 `widgets` 构建 |
| **增量构建与缓存** | Turborepo 的 content hash 缓存机制、远程缓存（Vercel Remote Cache） |
| **产物格式** | ESM / CJS / UMD 各自的使用场景、`"type": "module"` 的影响 |
| **sourcemap 策略** | 开发时需要、发布时是否需要？npm 包带 sourcemap 的利弊 |
| **CSS/样式处理** | 组件库的样式方案：CSS-in-JS / CSS Modules / Tailwind，构建时如何处理 |
| **Tree-shaking 友好性** | `sideEffects: false`、纯 ESM 导出、避免 barrel file 的陷阱 |

---

## 六、开发体验（DX）

| 考察点 | 具体问题方向 |
|--------|-------------|
| **本地开发联调** | 改了 `shared` 的代码，`widgets` 的 dev server 能否热更新？怎么实现？ |
| **统一 lint/format** | ESLint + Prettier 的配置共享、`@ai-workbench/eslint-config` 包 |
| **Git hooks** | husky + lint-staged 在 Monorepo 中的配置，只 lint 改动的包 |
| **文档与 Storybook** | 组件文档如何跨包聚合？Storybook 在 Monorepo 中的配置 |
| **Playground / Demo App** | 单独的 `apps/playground` 包，如何引用所有内部包做集成验证 |

---

## 七、测试策略

| 考察点 | 具体问题方向 |
|--------|-------------|
| **测试分层** | 单元测试（各包独立）→ 集成测试（跨包）→ E2E 测试（apps） |
| **测试工具配置** | Vitest 在 Monorepo 中的 workspace 配置 |
| **跨包 Mock** | 测试 `widgets` 时如何 mock `socket` 包？ |
| **覆盖率聚合** | 各包独立收集覆盖率，CI 中合并为整体报告 |
| **只测受影响的包** | 基于 `git diff` + 依赖图，只跑受变更影响的包的测试 |

---

## 八、CI/CD 与发布

| 考察点 | 具体问题方向 |
|--------|-------------|
| **CI 流水线设计** | 利用 Turborepo 缓存跳过未变更包的构建/测试 |
| **选择性发布** | 只发布有变更的包，Changesets 的工作流 |
| **预发布版本** | `alpha` / `beta` / `rc` 版本的管理 |
| **发布产物校验** | `publint` / `arethetypeswrong` 检查产物的 exports 是否正确 |
| **npm provenance** | 发布来源证明，供应链安全 |

---

## 九、开源特有考量

| 考察点 | 具体问题方向 |
|--------|-------------|
| **package.json 规范** | `exports` / `main` / `module` / `types` / `files` 的完整配置 |
| **README / CONTRIBUTING** | 每个包独立 README + 根目录贡献指南 |
| **License 管理** | 各包 License 一致性 |
| **Breaking Change 管理** | SemVer 严格遵守、CHANGELOG 自动生成 |
| **向后兼容** | 废弃 API 的 `@deprecated` 标记 + 迁移指南 |
| **最小发布体积** | `.npmignore` / `files` 字段精确控制发布内容 |

---

## 十、高级架构模式

| 考察点 | 具体问题方向 |
|--------|-------------|
| **插件化架构** | 组件注册表设计，第三方如何开发和注册自定义资产组件？ |
| **按需加载** | 用户只装 `@ai-workbench/widgets` 但只 import CodeEditor，其余能否被 tree-shake？ |
| **Barrel file 陷阱** | `index.ts` 统一导出导致所有组件被打包，如何解决？ |
| **运行时 vs 编译时的边界** | 哪些逻辑适合编译时处理（代码生成、类型推导）、哪些必须运行时？ |
| **多入口导出** | `@ai-workbench/widgets/code-editor` 子路径导出 vs 顶层 barrel |

---

## 考察点优先级（面试选题建议）

```
★★★ 必考（区分是否真正做过 Monorepo）
├── 拆包粒度决策 + 依赖方向
├── peerDependencies 策略
├── 幽灵依赖原理
├── 双格式输出 + exports 配置
└── 增量构建缓存机制

★★☆ 重要（区分深度）
├── Project References
├── Tree-shaking 友好性 + sideEffects
├── barrel file 陷阱
├── workspace 协议与发布替换
└── 本地开发联调热更新

★☆☆ 加分项（区分顶尖）
├── 远程缓存实现原理
├── publint / arethetypeswrong
├── 条件导出（node/browser/import/require）
├── 供应链安全（provenance）
└── 插件化 + 第三方扩展设计
```

这就是 Monorepo 在开源级别项目中可以展开的**全部考察维度**。需要我从中选题并给出带答案的完整面试题吗？

## 来自你的消息:
需要


## 来自 BrainMaker 的消息:
# Monorepo 开源级别项目考察点全景图（续完）

---

## 五、构建与产物（续）

| 考察点 | 具体问题方向 |
|--------|-------------|
| **CSS/样式处理** | 组件库的样式方案：CSS-in-JS / CSS Modules / Tailwind / vanilla-extract 在 Monorepo 下的差异 |
| **Tree Shaking 保障** | `sideEffects: false` 配置、ESM 纯函数标注 `/*#__PURE__*/`、barrel file（index.ts 统一导出）的 Tree Shaking 陷阱 |
| **Bundle Analyzer** | 如何分析每个包的产物体积？`bundlephobia`、`source-map-explorer` |

---

## 六、测试策略

| 考察点 | 具体问题方向 |
|--------|-------------|
| **测试金字塔在 Monorepo 中的分层** | 单元测试（包级别）→ 集成测试（包间交互）→ E2E 测试（整体应用） |
| **测试工具统一** | Jest / Vitest 在 Monorepo 中的配置方式、`projects` 字段 vs 每包独立配置 |
| **Mock 跨包依赖** | 包 A 测试时如何 mock 包 B 的导出？`jest.moduleNameMapper` vs `__mocks__` |
| **测试运行效率** | 只跑受影响包的测试：Turborepo `--filter` + Git diff，CI 中的增量测试 |
| **快照测试的维护成本** | 组件库中 snapshot test 的利弊、什么时候应该用 visual regression（Chromatic） |
| **契约测试** | 前后端共享类型包时，如何保证 API 契约没被破坏？Pact / 类型级测试 |

---

## 七、CI/CD 流水线

| 考察点 | 具体问题方向 |
|--------|-------------|
| **增量 CI** | 只构建/测试/lint 受影响的包，`turbo run build --filter=...[HEAD~1]` |
| **并行化** | CI 矩阵策略、Turborepo 并行任务图、GitHub Actions 中的 job 并行 |
| **发布流程** | Changesets 工作流：PR 中添加 changeset → 合并后自动创建 Release PR → 合并后自动 npm publish |
| **预发布版本** | `canary` / `alpha` / `beta` / `rc` 版本发布流程、`--pre` 模式 |
| **多包原子发布** | 一次 PR 涉及多包改动时，如何保证它们同时发布（或不发布）？ |
| **发布后验证** | 自动 `npm install` 验证发布产物可用性（smoke test） |
| **Docker 构建优化** | Monorepo 中 Docker 构建：`turbo prune` 裁剪出最小子集、多阶段构建 |

---

## 八、代码质量与规范

| 考察点 | 具体问题方向 |
|--------|-------------|
| **Lint 统一** | 根级 ESLint + 子包扩展、`@rushstack/eslint-patch` 解决插件查找路径问题 |
| **Commit 规范** | Conventional Commits + `commitlint` + `husky`，与 Changesets 的配合 |
| **代码格式化** | Prettier 统一配置、`lint-staged` 只格式化 staged 文件 |
| **API 文档自动生成** | TypeDoc / API Extractor 从类型自动生成 API 文档、API Report 文件用于 review |
| **Breaking Change 检测** | `@microsoft/api-extractor` 的 API Report 对比、semver 自动判断 |

---

## 九、包的 `package.json` 工程细节

| 考察点 | 具体问题方向 |
|--------|-------------|
| **`exports` 字段** | 条件导出 `import` / `require` / `types` / `default`，subpath exports |
| **`main` / `module` / `types`** | 传统字段与 `exports` 的关系、向后兼容策略 |
| **`files` 字段** | 控制 npm publish 产物范围、避免发布 `src/`、`__tests__/` |
| **`publishConfig`** | 发布时覆盖 `main` / `types` 路径（开发时指向源码，发布时指向构建产物） |
| **`engines` 约束** | 约束 Node.js 版本、pnpm 版本 |
| **`packageManager` 字段** | Corepack 自动安装正确版本的包管理器 |

---

## 十、实时通信 / Socket 层设计

| 考察点 | 具体问题方向 |
|--------|-------------|
| **SDK 分层** | Transport 层（WebSocket/SSE） → Protocol 层（消息编解码） → API 层（业务方法） |
| **重连策略** | 指数退避、最大重连次数、重连时的消息补偿（断点续传 vs 全量同步） |
| **心跳机制** | ping/pong 实现、超时判定、与浏览器 `visibilitychange` 的联动 |
| **消息队列与背压** | 流式数据过快时的缓冲策略、消费端来不及处理时的 drop / buffer 策略 |
| **序列化格式** | JSON vs MessagePack vs Protobuf 的 trade-off |
| **框架无关设计** | Socket SDK 不依赖 React，通过 `@ai-workbench/react-hooks` 包提供 React 绑定 |

---

## 十一、状态管理

| 考察点 | 具体问题方向 |
|--------|-------------|
| **状态归属** | 哪些状态在全局 Store？哪些在组件本地？哪些在 URL？ |
| **服务端状态 vs 客户端状态** | TanStack Query / SWR 管理服务端缓存 vs Zustand / Jotai 管理 UI 状态 |
| **跨组件通信** | 在插件化架构中，组件间如何通信而不产生耦合？EventBus / 状态订阅 / Context |
| **乐观更新** | 用户操作先更新 UI，失败后回滚的实现模式 |
| **状态持久化** | 部分状态需要持久化到 localStorage / IndexedDB，中间件模式 |

---

## 十二、插件化 / 可扩展性

| 考察点 | 具体问题方向 |
|--------|-------------|
| **插件注册机制** | 运行时注册 vs 构建时注册、Plugin Registry 的设计 |
| **插件隔离** | 插件的 CSS 隔离（Shadow DOM / CSS Scope）、JS 沙箱（iframe / Web Worker） |
| **插件间依赖** | 插件 A 依赖插件 B 的能力，如何声明和解析？ |
| **生命周期钩子** | `onInit` / `onActivate` / `onDeactivate` / `onDestroy`，类比 Webpack Plugin |
| **Capability 声明** | 插件声明自己提供的能力、消费的能力，系统自动 wire |

---

## 十三、性能优化

| 考察点 | 具体问题方向 |
|--------|-------------|
| **按需加载** | `React.lazy` + `Suspense`、路由级拆分、组件级拆分 |
| **流式渲染优化** | 流式内容仅追加不重渲、`useRef` + 命令式更新、虚拟滚动 |
| **大列表 / 大表格** | 虚拟化方案（react-window / TanStack Virtual）、滚动性能 |
| **Worker 卸载计算** | 重计算（如 Markdown 解析、代码高亮）放 Web Worker |
| **构建产物体积** | Bundle splitting 策略、共享依赖的提取（`splitChunks`） |
| **运行时性能监控** | Performance Observer API、Long Task 检测、自定义指标上报 |

---

## 十四、文档与开发者体验（DX）

| 考察点 | 具体问题方向 |
|--------|-------------|
| **Storybook 集成** | Monorepo 中如何配置 Storybook 加载多个包的组件？ |
| **Playground / 示例应用** | `apps/playground` 包，实时展示所有组件和交互 |
| **README 与 Contributing Guide** | 开源项目的标准文档结构 |
| **本地开发启动体验** | 一条命令启动所有依赖：`pnpm dev`，热更新跨包生效 |
| **IDE 支持** | VSCode workspace 推荐扩展、调试配置、TypeScript 多项目支持 |

---

## 十五、安全

| 考察点 | 具体问题方向 |
|--------|-------------|
| **依赖安全审计** | `pnpm audit` / Snyk / Socket.dev，CI 中自动扫描 |
| **Supply Chain 攻击防护** | lockfile 完整性校验、npm provenance、Sigstore 签名 |
| **XSS 防护** | 流式 Markdown 渲染中的 HTML 注入风险、DOMPurify |
| **CSRF / Token 管理** | Socket 长连接的鉴权方式：首次握手传 token vs 每条消息签名 |
| **包权限控制** | npm 2FA、`publishConfig.access`、GitHub Branch Protection |

---

## 十六、监控与可观测性

| 考察点 | 具体问题方向 |
|--------|-------------|
| **错误边界** | React Error Boundary 在插件化架构中的层级设计、错误不跨插件传播 |
| **日志分级** | SDK 层的 debug / info / warn / error，生产环境按级别过滤 |
| **埋点设计** | 组件曝光、用户交互行为、AI 生成内容的使用率追踪 |
| **Source Map 上传** | 构建时上传 Source Map 到 Sentry，生产环境不暴露 |

---

## 总结：考察维度全景脑图

```
Monorepo 开源项目
├── 📦 包架构
│   ├── 拆包粒度
│   ├── 依赖方向（DAG）
│   ├── 循环依赖检测
│   └── 公共包边界
├── 🔧 工具链
│   ├── 包管理器（pnpm）
│   ├── 任务编排（Turborepo/Nx）
│   ├── 构建工具（tsup/Rollup）
│   └── 版本管理（Changesets）
├── 🏗️ TypeScript 工程化
│   ├── Project References
│   ├── 类型导出策略
│   └── 路径别名
├── 📋 package.json 细节
│   ├── exports / main / module
│   ├── files / publishConfig
│   └── peerDependencies
├── 🧪 测试
│   ├── 分层策略
│   ├── 增量测试
│   └── 契约测试
├── 🚀 CI/CD
│   ├── 增量构建
│   ├── 发布流程
│   └── Docker 优化
├── 🔌 插件化
│   ├── 注册机制
│   ├── 隔离策略
│   └── 生命周期
├── ⚡ 性能
│   ├── 按需加载
│   ├── 流式优化
│   └── Worker 卸载
├── 🔒 安全
│   ├── 依赖审计
│   ├── XSS 防护
│   └── 供应链攻击
├── 📊 监控
│   ├── 错误边界
│   ├── 日志分级
│   └── Source Map
└── 📖 DX
    ├── Storybook
    ├── 本地开发体验
    └── 文档
```

---

> **面试官使用建议**：以上 **16 大维度、80+ 个考察点** 不需要全部考察。根据候选人级别和岗位方向，从每个维度中挑 1-2 个深入即可。资深候选人应该在至少 10 个维度上有实战经验和深度见解。

## 来自你的消息:
将以上16点总结在一个表格里


## 来自 BrainMaker 的消息:
# Monorepo 开源级别项目考察点总览

| # | 考察维度 | 核心考察点 |
|---|---------|-----------|
| **1** | **包划分与架构设计** | 拆包粒度决策、关注点分离（类型包/运行时包/副作用包）、依赖方向 DAG 无环、循环依赖检测（madge）、公共包防"垃圾桶"化、跨框架 Headless 复用设计 |
| **2** | **工具链选型** | pnpm vs yarn vs npm workspaces 对比、幽灵依赖治理、任务编排引擎（Turborepo/Nx/Lerna）、构建工具（tsup/unbuild/Rollup/esbuild）、双格式 ESM+CJS 输出、版本管理与发布（Changesets） |
| **3** | **TypeScript 工程化** | Project References + composite 增量编译、路径别名 vs 包引用（源码/产物切换）、`.d.ts` 生成与 `typesVersions`/`exports.types`、根 `tsconfig.base.json` 严格模式继承、纯类型包设计 |
| **4** | **依赖管理深水区** | `workspace:*` 协议与发布替换、peerDependencies 策略（React 放哪层）、依赖提升与 `shamefully-hoist` 代价、版本一致性工具（syncpack/manypkg）、构建时 externalize 策略 |
| **5** | **构建与产物** | 拓扑排序构建顺序、增量构建与远程缓存、ESM/CJS/UMD 产物格式、sourcemap 策略、CSS 方案（CSS-in-JS/Modules/Tailwind）在 Monorepo 下的差异、Tree Shaking 保障（`sideEffects`/barrel file 陷阱）、Bundle Analyzer |
| **6** | **测试策略** | 测试金字塔分层（单元→集成→E2E）、Vitest/Jest Monorepo 配置、Mock 跨包依赖、增量测试（`--filter` + Git diff）、快照测试 vs Visual Regression（Chromatic）、前后端契约测试（Pact） |
| **7** | **CI/CD 流水线** | 增量 CI（只构建受影响包）、并行化任务图与 CI 矩阵、Changesets 自动发布工作流、预发布版本（canary/alpha/beta/rc）、多包原子发布、发布后 smoke test、Docker `turbo prune` + 多阶段构建 |
| **8** | **代码质量与规范** | ESLint 根级统一 + 子包扩展、Conventional Commits + commitlint + husky、Prettier + lint-staged、TypeDoc / API Extractor 自动文档、Breaking Change 检测与 semver 判断 |
| **9** | **`package.json` 工程细节** | `exports` 条件导出（import/require/types/default）、subpath exports、`files` 白名单控制发布内容、`main`/`module`/`types` 字段兼容旧工具、`publishConfig` 覆盖策略 |
| **10** | **开发体验（DX）** | 根级 `dev` 一键启动所有包、Hot Reload 跨包生效（源码引用 vs watch rebuild）、包脚手架 `create-package` 生成器（Plop/Turbo Gen）、IDE 智能跳转与类型推导、调试跨包代码的 sourcemap 配置 |
| **11** | **文档与示例** | Storybook Monorepo 集成（组件库可视化）、Docusaurus/VitePress 文档站点、Playground 包（在线体验）、README 自动同步与 badge 生成、CHANGELOG 自动生成（Changesets） |
| **12** | **性能优化** | 包体积预算（`size-limit`）、按需加载（dynamic import 拆包策略）、共享依赖去重（`pnpm dedupe`）、构建缓存命中率监控、CI 耗时分析与瓶颈定位 |
| **13** | **安全与合规** | 依赖漏洞扫描（`pnpm audit`/Snyk/Socket）、License 合规检查（`license-checker`）、供应链攻击防护（lockfile 完整性校验）、npm provenance（SLSA 签名发布） |
| **14** | **版本与兼容策略** | 语义化版本（SemVer）严格遵守、独立版本 vs 固定版本（Fixed mode）策略选择、Breaking Change 升级指南与 codemod 提供、多版本共存（v1/v2 分支 or `exports` 子路径）、Node/浏览器兼容矩阵（browserslist + engines） |
| **15** | **社区与协作治理** | CONTRIBUTING.md 贡献指南、Issue/PR 模板、CODEOWNERS 按包分配 reviewer、RFC 流程（重大变更先写提案）、Bot 自动化（labeler/stale/auto-merge）、CLA 签署 |
| **16** | **可观测性与运行时** | 错误上报 SDK 的包化设计（`@scope/telemetry`）、性能埋点与指标采集、Feature Flag 包化管理、日志分级与跨包 trace 串联、灰度发布与 A/B 测试基础设施 |

> **一句话总结**：开源级 Monorepo 考察的是 **"从拆包架构 → 工具链 → 类型系统 → 依赖管理 → 构建产物 → 测试 → CI/CD → 代码规范 → 包元数据 → 开发体验 → 文档 → 性能 → 安全 → 版本策略 → 社区治理 → 运行时可观测"** 的全链路工程能力。

## 来自你的消息:
请给我1-5维度的面试题和答案


## 来自 BrainMaker 的消息:
# hejie2222 Monorepo 开源级别项目面试题与答案（维度 1-5）

---

## 一、包划分与架构设计

### Q1.1：在一个 AI 协作工具的 Monorepo 中，你会如何决定拆包粒度？请以 socket 通信、UI 组件、共享类型为例说明。

**答案：**

拆包的核心原则是 **"独立发布、独立复用、独立演进"**，具体判断标准：

```
packages/
├── @ai-workbench/types        # 纯类型包（零运行时）
├── @ai-workbench/socket       # 通信层（与框架无关）
├── @ai-workbench/react-hooks  # React 绑定层（依赖 socket）
├── @ai-workbench/widgets      # UI 组件库（依赖 hooks + types）
├── @ai-workbench/shared       # 纯工具函数（无状态、无副作用）
└── apps/
    └── web                    # 主应用（消费以上所有包）
```

**判断要不要拆的三个问题：**

| 问题 | 答 Yes → 拆 | 答 No → 合并 |
|------|------------|-------------|
| 这部分能被不同消费者独立使用吗？ | socket 可被 Node CLI 和 React 应用同时使用 | 某个内部 helper 只被一个组件用 |
| 它的发布节奏与其他部分不同吗？ | types 改动频率远低于 widgets | 两个模块总是一起改 |
| 它的依赖图谱与宿主明显不同吗？ | socket 依赖 `ws`，widgets 依赖 `react` | 依赖完全重叠 |

**过度拆分的代价：**
- 每多一个包就多一套 `package.json`、`tsconfig.json`、构建配置
- 跨包调试链路变长，sourcemap 配置复杂
- 版本发布矩阵指数级增长

**经验法则：** 初期宁可少拆（3-5 个包），等到出现明确的复用需求或发布节奏分化时再拆。

---

### Q1.2：如何保证包之间的依赖方向是单向无环的（DAG）？如果出现循环依赖怎么排查和解决？

**答案：**

**保证 DAG 的设计原则：**

```
层级模型（从下到上只能单向依赖）：

  apps/web          ← 顶层消费者
     ↓
  @ai-workbench/widgets     ← UI 层
     ↓
  @ai-workbench/react-hooks ← 绑定层
     ↓
  @ai-workbench/socket      ← 通信层
     ↓
  @ai-workbench/shared      ← 工具层
     ↓
  @ai-workbench/types       ← 类型层（最底层，零依赖）
```

**规则：上层可以依赖下层，下层绝不依赖上层、同层之间不互相依赖。**

**检测循环依赖：**

```bash
# 方式一：madge（文件级别循环检测）
npx madge --circular --extensions ts packages/

# 方式二：Turborepo 会在拓扑排序时报错
turbo run build
# Error: cyclic dependency detected: @ai-workbench/socket → @ai-workbench/shared → @ai-workbench/socket

# 方式三：pnpm 自带检测
pnpm why -r @ai-workbench/socket
```

**解决循环依赖的三种模式：**

```
场景：socket 和 shared 互相依赖

# ❌ 循环
socket → shared (用 shared 的 utils)
shared → socket (用 socket 的类型定义)

# ✅ 解法 1：提取第三个包
socket → shared (utils)
socket → types  (类型)
shared → types  (类型)

# ✅ 解法 2：依赖反转（DI）
# socket 定义接口，shared 实现接口，通过运行时注入
// socket/src/interfaces.ts
export interface ILogger { log(msg: string): void }

// shared/src/logger.ts
import type { ILogger } from '@ai-workbench/socket' // ❌ 还是循环了

// 正确做法：接口放到 types 包
// types/src/logger.ts
export interface ILogger { log(msg: string): void }

# ✅ 解法 3：合并（如果两个包确实高度耦合，说明不该拆）
```

---

### Q1.3：`shared` 公共包容易沦为"垃圾桶"，你在实践中如何防止这种情况？

**答案：**

**"垃圾桶化"的典型症状：**
- `shared` 包依赖了 React、lodash、dayjs、axios……几乎什么都有
- 任何包改动都触发 `shared` 重新构建
- 新成员不知道某个函数该放哪里，默认扔 `shared`

**防治策略：**

```
# 1. 明确 shared 的准入规则（写在 CONTRIBUTING.md 里）
准入条件（同时满足）：
  ✅ 被 ≥ 2 个包使用
  ✅ 无框架依赖（不依赖 React/Vue/Node 特有 API）
  ✅ 纯函数、无副作用
  ✅ 体积 < 1KB (gzipped)

# 2. 用 ESLint 规则限制 shared 的 import
// .eslintrc.js (packages/shared/)
{
  rules: {
    'no-restricted-imports': ['error', {
      patterns: ['react', 'react-dom', '@ai-workbench/socket', '@ai-workbench/widgets']
    }]
  }
}

# 3. 按职责进一步细分 shared 的内部结构
packages/shared/
├── src/
│   ├── string/       # 字符串工具
│   ├── date/         # 日期工具
│   ├── validation/   # 校验工具
│   └── index.ts      # 显式声明公开 API
```

```
# 4. 定期审计：找出只被一个包使用的函数，将其移回那个包
# 用脚本扫描：
grep -r "from '@ai-workbench/shared'" packages/ --include="*.ts" \
  | awk -F: '{print $1}' | sort | uniq -c | sort -rn
```

**终极原则：** shared 应该是一个"高内聚的工具集"，而不是"放不下的东西的收容所"。如果 shared 的 `package.json` 出现了 `dependencies`，就要警惕了——理想的 shared 应该是 **零外部依赖** 的。

---

## 二、工具链选型

### Q2.1：请对比 pnpm workspace、yarn workspace、npm workspace 的核心差异，为什么开源 Monorepo 项目普遍选 pnpm？

**答案：**

| 维度 | pnpm | yarn (v3+/Berry) | npm (v7+) |
|------|------|-------------------|-----------|
| **node_modules 结构** | 内容寻址存储 + 符号链接，非扁平 | PnP（零 node_modules）或扁平 | 扁平提升（hoist） |
| **幽灵依赖** | ✅ 天然杜绝（严格隔离） | PnP 模式杜绝，node_modules 模式不行 | ❌ 无法杜绝 |
| **磁盘效率** | 全局 store 硬链接，100 个项目只存一份 | PnP 用 zip，也很高效 | 每个项目完整 copy |
| **安装速度** | 最快（硬链接免复制） | 较快 | 最慢 |
| **workspace 协议** | `workspace:*` / `workspace:^` | 支持 | 不支持（用 `file:`） |
| **生态兼容性** | 极好（兼容 node_modules 布局） | PnP 模式兼容性差（需要插件） | 最好（原生） |
| **lock 文件** | `pnpm-lock.yaml`（可读性好） | `yarn.lock`（v3 变为 yaml） | `package-lock.json` |
| **overrides 覆盖** | `pnpm.overrides` | `resolutions` | `overrides`（v8.3+） |

**pnpm 被广泛选择的核心原因：**

```
# 幽灵依赖示例
# npm/yarn 扁平结构下：
node_modules/
├── express/
├── accepts/          ← express 的依赖，被提升到顶层
└── my-app/
    └── src/index.ts
      import accepts from 'accepts'  // ✅ 能 import（但 package.json 没声明！）

# pnpm 严格结构下：
node_modules/
├── .pnpm/            ← 真实包都在这里（硬链接到全局 store）
│   ├── express@4.18.2/node_modules/
│   │   ├── express → <store>/express
│   │   └── accepts → <store>/accepts  ← accepts 只在 express 内部可见
│   └── accepts@1.3.8/node_modules/
│       └── accepts → <store>/accepts
├── express → .pnpm/express@4.18.2/node_modules/express  ← 符号链接
└── my-app/
    └── src/index.ts
      import accepts from 'accepts'  // ❌ 报错！强制你必须声明依赖
```

**结论：** pnpm 的严格隔离在 Monorepo 场景下尤为重要——它迫使每个包显式声明自己的依赖，避免了"在本地跑得通、发布后找不到依赖"的经典问题。

---

### Q2.2：Turborepo 的缓存机制是怎么工作的？什么情况下缓存会失效？

**答案：**

**Turborepo 缓存原理：**

```
turbo run build --filter=@ai-workbench/shared

Turborepo 的工作流程：
1. 计算任务的"输入指纹" (hash)
2. 用 hash 查找缓存
3. 命中 → 直接恢复产物 + 回放日志
4. 未命中 → 执行任务 → 缓存产物
```

**Hash 的计算输入：**

```jsonc
// turbo.json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],        // 上游包的 build 任务
      "inputs": ["src/**", "tsconfig.json", "package.json"],
      "outputs": ["dist/**"],
      "env": ["NODE_ENV"]             // 纳入 hash 的环境变量
    }
  }
}
```

```
Hash = hash(
  任务名 ("build")
  + 包名 ("@ai-workbench/shared")
  + inputs 文件的内容 hash
  + 上游依赖包的 build 产物 hash（递归）
  + 指定的环境变量值
  + turbo.json 本身的配置
  + lockfile 中相关依赖的版本
)
```

**缓存失效的场景：**

| 场景 | 原因 | 解决方案 |
|------|------|---------|
| 改了源码文件 | `inputs` 中的文件内容变了 | 正常行为 |
| 改了上游包 | `^build` 导致上游 hash 变化，递归传播 | 正常行为 |
| 改了 `turbo.json` | 配置变化 → hash 变化 | 正常行为 |
| 换了 Node 版本 | 默认不纳入 hash | 手动加入 `"globalPassThroughEnv": ["NODE_VERSION"]` |
| CI 环境 vs 本地环境 | 环境变量不同 | 用 `env` / `globalEnv` 显式声明 |
| lockfile 变化 | 安装了新依赖 | Turborepo 默认会考虑 lockfile |
| `inputs` 配置太宽 | 改了 README 也触发重建 | 精确配置 `inputs: ["src/**", "*.config.*"]` |

**远程缓存（团队共享）：**

```bash
# 登录 Vercel 远程缓存
npx turbo login
npx turbo link

# 或自建远程缓存服务器（ducktape/turborepo-remote-cache）
# turbo.json
{
  "remoteCache": {
    "signature": true  // 启用签名验证，防篡改
  }
}

# 效果：同事 A 构建过的包，同事 B 和 CI 都能直接复用
# 典型加速效果：CI 从 8min → 30s
```

---

### Q2.3：tsup、unbuild、Rollup、esbuild 作为库的构建工具，分别适合什么场景？在 Monorepo 中你会怎么选？

**答案：**

| 工具 | 本质 | 适合场景 | 不适合场景 |
|------|------|---------|-----------|
| **esbuild** | Go 编写的超快打包器 | 应用构建、开发服务器（Vite 底层） | 不生成 `.d.ts`、不支持某些 TS 特性（decorators） |
| **tsup** | esbuild 的上层封装 | ⭐ **库打包首选**，零配置 ESM+CJS+DTS | 需要极度自定义 Rollup 插件链时 |
| **unbuild** | Rollup 的上层封装（unjs 生态） | 零配置、被动构建（stub 模式神器） | 非 unjs 生态项目 |
| **Rollup** | 经典 JS 打包器 | 需要精细控制插件链、特殊产物格式 | 配置繁琐，不适合快速迭代 |
| **Vite lib mode** | Rollup + esbuild 的组合 | 组件库（带 CSS 处理需求时） | 纯 TS 工具库（杀鸡用牛刀） |

**Monorepo 中的推荐策略：**

```
packages/
├── types/          → 不需要构建工具（tsc --emitDeclarationOnly）
├── shared/         → tsup（纯 TS 工具库，零配置最省心）
├── socket/         → tsup（纯 TS 通信库）
├── react-hooks/    → tsup（需要 external react）
├── widgets/        → Vite lib mode（组件库，需处理 CSS/SVG）
└── apps/web/       → Vite / Next.js（应用级构建）
```

**tsup 的典型配置（以 shared 包为例）：**

```typescript
// packages/shared/tsup.config.ts
import { defineConfig } from 'tsup'

export default defineConfig({
  entry: ['src/index.ts'],
  format: ['esm', 'cjs'],      // 双格式输出
  dts: true,                    // 自动生成 .d.ts
  splitting: false,             // 库一般不需要 code splitting
  sourcemap: true,
  clean: true,
  external: [],                 // shared 包零外部依赖，不需要 external
  treeshake: true,
})
```

**unbuild 的 stub 模式（开发体验杀手级特性）：**

```bash
# unbuild 的 stub 模式：不真正构建，而是生成一个代理文件
# 代理文件直接 jiti 引用源码，实现"改源码立即生效"
npx unbuild --stub

# 生成的 dist/index.mjs：
# import jiti from 'jiti'
# export default jiti(null, { esmResolve: true })('/path/to/src/index.ts')
# → 运行时直接执行源码，无需 watch + rebuild
```

---

## 三、TypeScript 工程化

### Q3.1：解释 TypeScript Project References 在 Monorepo 中的作用，`composite` 和 `references` 分别做什么？

**答案：**

**核心问题：** Monorepo 中有 10 个包、数千个 TS 文件。如果用一个 `tsconfig.json` 编译全部，速度慢、IDE 卡顿。

**Project References 的解法：** 将类型检查拆分为多个"项目"，每个项目独立编译并缓存增量结果（`.tsbuildinfo` 文件）。

```jsonc
// packages/shared/tsconfig.json
{
  "compilerOptions": {
    "composite": true,           // ← 关键！标记这是一个可被引用的"子项目"
    "declaration": true,         // composite 强制要求开启
    "declarationMap": true,      // 可选：支持"Go to Definition"跳转到源码
    "outDir": "dist",
    "rootDir": "src"
  },
  "include": ["src"]
}

// packages/socket/tsconfig.json
{
  "compilerOptions": {
    "composite": true,
    "outDir": "dist",
    "rootDir": "src"
  },
  "references": [
    { "path": "../shared" },      // ← 声明依赖 shared 的类型
    { "path": "../types" }
  ],
  "include": ["src"]
}

// tsconfig.json (根目录，编排用)
{
  "files": [],                   // 根配置本身不编译任何文件
  "references": [
    { "path": "packages/types" },
    { "path": "packages/shared" },
    { "path": "packages/socket" },
    { "path": "packages/react-hooks" },
    { "path": "packages/widgets" }
  ]
}
```

**`composite` 做了什么：**

```
1. 强制开启 declaration（必须输出 .d.ts）
2. 强制开启 incremental（生成 .tsbuildinfo 缓存文件）
3. 限制编译范围必须由 include/files 明确指定（不能隐式扩散）
4. rootDir 默认变为 tsconfig.json 所在目录
→ 这些约束让 TS 编译器可以安全地"只看 .d.ts，不看源码"来引用上游项目
```

**`references` 做了什么：**

```
1. 告诉 TS 编译器：这个项目依赖哪些其他项目
2. tsc --build（简写 tsc -b）会按拓扑顺序编译：types → shared → socket → ...
3. 增量编译：只重新编译发生变化的项目及其下游
4. IDE 跳转："Go to Definition" 可以通过 declarationMap 跳到源码
```

**实际编译命令：**

```bash
# 从根目录编译所有项目（拓扑排序 + 增量）
tsc --build

# 只编译 socket 及其上游依赖
tsc --build packages/socket

# 清除增量缓存
tsc --build --clean

# 强制全量重编
tsc --build --force
```

---

### Q3.2：开发时 `import { xxx } from '@ai-workbench/shared'` 到底引用的是什么？源码还是编译产物？如何配置才能兼顾开发体验和发布正确性？

**答案：**

这是 Monorepo 开发体验的核心问题。有三种策略：

**策略一：引用编译产物（传统方式）**

```jsonc
// packages/shared/package.json
{
  "name": "@ai-workbench/shared",
  "main": "dist/index.js",
  "types": "dist/index.d.ts"
}
```

```
开发流程：改 shared 源码 → 手动 build → socket 才能看到变化
缺点：每次改动都要 rebuild，DX 极差
补救：watch 模式（tsup --watch），但有延迟、占进程
```

**策略二：引用源码（推荐开发时使用）**

```jsonc
// packages/shared/package.json
{
  "name": "@ai-workbench/shared",
  "main": "dist/index.js",       // 发布时用
  "types": "dist/index.d.ts",    // 发布时用
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.mjs",
      "require": "./dist/index.js"
    }
  },
  // 开发时用的字段（TS + 打包器会优先识别）
  "publishConfig": {
    "main": "dist/index.js",
    "types": "dist/index.d.ts"
  }
}

// packages/shared/tsconfig.json
// 通过 Project References，IDE 的 TS 服务器直接看源码的类型
```

```typescript
// 方式 A：tsconfig.json 的 paths 映射到源码
// tsconfig.base.json
{
  "compilerOptions": {
    "paths": {
      "@ai-workbench/shared": ["packages/shared/src/index.ts"],
      "@ai-workbench/socket": ["packages/socket/src/index.ts"]
    }
  }
}

// 方式 B：package.json 用 "source" 字段 + 打包器识别
// packages/shared/package.json
{
  "source": "src/index.ts"    // tsup/unbuild/Vite 会优先读这个
}

// 方式 C：unbuild --stub 模式（前面提到的代理文件方案）
```

**策略三：TypeScript 5.x 的 customConditions（最现代方案）**

```jsonc
// packages/shared/package.json
{
  "exports": {
    ".": {
      "development": "./src/index.ts",   // 开发时直接指向源码
      "types": "./dist/index.d.ts",
      "import": "./dist/index.mjs",
      "require": "./dist/index.js"
    }
  }
}

// tsconfig.base.json
{
  "compilerOptions": {
    "customConditions": ["development"]   // TS 5.0+ 支持
  }
}
```

**推荐组合：**

```
开发时：Project References + tsconfig paths 指向源码
      → IDE 类型推导直接读源码，无需 build
      → Vite 的 dev server 通过 optimizeDeps 或 TS paths 直接编译源码

构建时：tsup/unbuild 正常构建产物
      → 产物放 dist/

发布时：publishConfig 覆盖 main/types 指向 dist/
      → npm publish 后消费者引用的是编译产物
```

---

### Q3.3：纯类型包（zero-runtime）如何设计？它的 `package.json` 和 `tsconfig.json` 有什么特殊之处？

**答案：**

```
# 纯类型包的特征：
# 1. 只导出 TypeScript 类型（type, interface, enum 等）
# 2. 编译后产物只有 .d.ts，没有 .js
# 3. 消费者 import 后不会增加任何运行时体积
```

```jsonc
// packages/types/package.json
{
  "name": "@ai-workbench/types",
  "version": "1.0.0",
  "types": "dist/index.d.ts",          // 唯一入口
  "exports": {
    ".": {
      "types": "./dist/index.d.ts"     // 只有 types 条件
    },
    "./socket": {
      "types": "./dist/socket.d.ts"
    },
    "./widget": {
      "types": "./dist/widget.d.ts"
    }
  },
  "files": ["dist"],                   // 发布时只包含 .d.ts 文件
  "scripts": {
    "build": "tsc --emitDeclarationOnly"  // 只生成类型声明
  },
  // 没有 "main", 没有 "module"，因为没有运行时代码
  "devDependencies": {
    "typescript": "^5.4.0"
  }
  // 注意：dependencies 应该为空（纯类型包不应有运行时依赖）
}
```

```jsonc
// packages/types/tsconfig.json
{
  "extends": "../../tsconfig.base.json",
  "compilerOptions": {
    "composite": true,
    "declaration": true,
    "emitDeclarationOnly": true,       // ← 关键！只输出 .d.ts
    "outDir": "dist",
    "rootDir": "src"
  },
  "include": ["src"]
}
```

```typescript
// packages/types/src/index.ts
export type { SocketMessage, SocketEvent } from './socket'
export type { WidgetConfig, WidgetProps } from './widget'
export type { User, Workspace } from './models'

// 注意：不能有任何运行时代码
// ❌ export const DEFAULT_CONFIG = { ... }  ← 这是运行时代码
// ❌ export enum Status { ... }             ← enum 会生成运行时代码！
// ✅ export const enum Status { ... }       ← const enum 内联，无运行时
// ⚠️ 但 const enum 在 --isolatedModules 下有问题
// ✅ 最佳：用 union type 替代 enum
export type Status = 'idle' | 'loading' | 'error' | 'success'
```

**消费者使用：**

```typescript
// packages/socket/src/client.ts
import type { SocketMessage } from '@ai-workbench/types'
//     ^^^^ 使用 type-only import，确保编译后完全消除

// 如果消费者忘记用 type import：
import { SocketMessage } from '@ai-workbench/types'
// 在 verbatimModuleSyntax: true（TS 5.0+）下会报错
// 在 importsNotUsedAsValues: "error" 下也会报错
```

---

## 四、依赖管理深水区

### Q4.1：`workspace:*` 协议是什么？发布到 npm 时会怎样处理？如果用 `workspace:^` 又有什么区别？

**答案：**

```jsonc
// packages/socket/package.json
{
  "dependencies": {
    "@ai-workbench/shared": "workspace:*",  // 开发时引用本地包
    "@ai-workbench/types": "workspace:^"    // 开发时引用本地包
  }
}
```

**`workspace:*` vs `workspace:^` vs `workspace:~`：**

| 协议 | 开发时含义 | 发布时自动替换为 | 适用场景 |
|------|----------|----------------|---------|
| `workspace:*` | 引用本地包 | `1.2.3`（精确版本） | 内部紧耦合包，必须版本一致 |
| `workspace:^` | 引用本地包 | `^1.2.3`（兼容版本） | 允许消费者用更高的 minor/patch |
| `workspace:~` | 引用本地包 | `~1.2.3`（补丁兼容） | 只允许 patch 级别差异 |

**发布时的替换过程（以 Changesets 为例）：**

```bash
# 开发时 package.json
"@ai-workbench/shared": "workspace:^"

# pnpm publish 或 changeset publish 时自动替换
# 假设 @ai-workbench/shared 当前版本是 2.1.0
"@ai-workbench/shared": "^2.1.0"

# 如果用 workspace:*
"@ai-workbench/shared": "2.1.0"   # 精确版本
```

**关键注意点：**

```bash
# 1. npm publish 不认识 workspace: 协议
# 如果直接 npm publish，会报错：
# Error: Unsupported URL Type "workspace:": workspace:^

# 必须通过以下方式发布（它们会自动替换）：
pnpm publish          # pnpm 原生支持替换
changeset publish

## 来自你的消息:
5,7,9,10这几个维度也给我面试题和答案


## 来自 BrainMaker 的消息:
# Monorepo 开源级别项目面试题与答案（维度 5、7、9、10）

---

## 五、构建与产物

### Q5.1：Monorepo 中多个包存在依赖关系，构建顺序如何保证？如果包 A 依赖包 B，包 B 又依赖包 C，如何实现正确且高效的构建？

**答案：**

核心机制是 **拓扑排序（Topological Sort）**，任务编排引擎会根据 `package.json` 中声明的 workspace 依赖，自动推导出一张 DAG（有向无环图），从叶子节点开始构建。

```
依赖关系：app → widgets → hooks → socket → types

构建顺序（拓扑排序）：
  types → socket → hooks → widgets → app
  (从无依赖的叶子节点开始)

同层无依赖的包可以并行：
  types ──→ socket ──→ hooks ──→ widgets ──→ app
  types ──→ shared ──↗          ↗
                    (并行)
```

**Turborepo 配置：**

```json
// turbo.json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],  // "^" 表示先构建上游依赖
      "outputs": ["dist/**"],
      "inputs": ["src/**", "tsconfig.json", "package.json"]
    },
    "dev": {
      "dependsOn": ["^build"],  // dev 之前也要确保依赖已构建
      "cache": false,
      "persistent": true
    }
  }
}
```

**`^build` 的含义（关键考点）：**

```
"dependsOn": ["^build"]
    ^符号 = 先递归构建当前包在 package.json 中声明的所有 workspace 依赖
    没有^ = 只是当前包内的任务依赖（如 "先 lint 再 build"）

示例对比：
  "dependsOn": ["^build"]     → 先构建 types, socket, hooks，再构建 widgets
  "dependsOn": ["lint"]       → 同一个包内先跑 lint，再跑 build
  "dependsOn": ["^build", "lint"] → 两者都要
```

**Nx 的等价配置：**

```json
// nx.json
{
  "targetDefaults": {
    "build": {
      "dependsOn": ["^build"],
      "inputs": ["production"],
      "outputs": ["{projectRoot}/dist"]
    }
  }
}
```

**常见坑点：**
- 如果漏写 `"dependsOn": ["^build"]`，turbo 会并行构建所有包，导致依赖包的产物还没生成就开始编译消费者
- 如果使用 TypeScript Project References 的源码直接引用模式（不走构建产物），则可以跳过上游构建，但运行时仍需确保产物存在

---

### Q5.2：什么是远程缓存？它是如何工作的？请解释 Turborepo 缓存命中的判断机制。

**答案：**

**远程缓存的本质：** 把构建产物和日志以 hash 为 key 存储到远端（Vercel Remote Cache / 自建 S3），团队任何成员或 CI 命中相同 hash 时直接下载产物，跳过构建。

**Hash 计算机制：**

```
任务 Hash = hash(
  ① 任务相关的源文件内容（由 inputs 字段指定）
  ② package.json 中声明的依赖版本
  ③ 上游依赖任务的 hash（递归）
  ④ 环境变量（由 env 字段指定）
  ⑤ turbo.json 中该任务的配置
  ⑥ 使用的包管理器和 lockfile 相关内容
)
```

**完整的缓存命中流程：**

```
开发者执行 turbo run build --filter=widgets

1. 计算 widgets:build 的 hash → abc123
2. 查本地缓存 → node_modules/.cache/turbo/abc123
   ├── 命中 → 直接还原 dist/ 目录 + 重放构建日志（< 100ms）
   └── 未命中 → 查远程缓存（Vercel / 自建）
       ├── 命中 → 下载产物到本地，还原 dist/
       └── 未命中 → 执行真实构建，构建完成后上传到本地 + 远程缓存
```

**turbo.json 中与缓存相关的关键配置：**

```json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "inputs": [
        "src/**",
        "tsconfig.json",
        "package.json",
        "!src/**/*.test.ts"    // 排除测试文件，测试改动不影响构建缓存
      ],
      "outputs": ["dist/**"],  // 缓存还原时恢复这些目录
      "env": ["NODE_ENV", "API_URL"],  // 这些环境变量参与 hash 计算
      "passThroughEnv": ["CI"] // 透传但不参与 hash
    }
  }
}
```

**一个真实场景：**

```
CI 流水线（main 分支）：
  1. turbo run build → 所有包构建完成，产物上传远程缓存

开发者本地（feature 分支，只改了 widgets/src/Button.tsx）：
  2. turbo run build
     - types:build    → hash 未变 → 远程缓存命中 ✅（0.2s）
     - socket:build   → hash 未变 → 远程缓存命中 ✅（0.1s）
     - hooks:build    → hash 未变 → 远程缓存命中 ✅（0.1s）
     - widgets:build  → hash 变了 → 真实构建 ❌（3.2s）
     - app:build      → 上游 hash 变了 → 真实构建 ❌（5.1s）

  总耗时：8.7s（全量构建原本需要 45s）
```

**自建远程缓存：**

```bash
# 使用开源方案 ducktape 或 turborepo-remote-cache
# 本质上是一个 HTTP 服务器，实现 Turborepo 的缓存协议

# GET  /v8/artifacts/:hash → 下载缓存
# PUT  /v8/artifacts/:hash → 上传缓存
# POST /v8/artifacts/events → 上报事件

# .turbo/config.json
{
  "teamId": "team_xxx",
  "apiUrl": "https://cache.internal.company.com"
}
```

---

### Q5.3：如何为一个共享工具包同时输出 ESM 和 CJS 格式？请用 tsup 写出完整配置并解释 `package.json` 中的导出字段。

**答案：**

**tsup 配置：**

```typescript
// packages/shared/tsup.config.ts
import { defineConfig } from 'tsup'

export default defineConfig({
  entry: ['src/index.ts'],        // 入口
  format: ['esm', 'cjs'],         // 同时输出两种格式
  dts: true,                      // 生成 .d.ts 类型声明
  splitting: false,                // CJS 不支持 code splitting
  sourcemap: true,
  clean: true,                     // 构建前清空 dist/
  target: 'es2020',
  outDir: 'dist',
  external: ['react', 'react-dom'], // 不打包 peer deps
  treeshake: true,                  // 启用 tree shaking
  // 输出文件：
  // dist/index.mjs   (ESM)
  // dist/index.js    (CJS)
  // dist/index.d.ts  (类型)
  // dist/index.d.mts (ESM 类型)
})
```

**package.json 导出配置：**

```json
{
  "name": "@ai-workbench/shared",
  "version": "1.0.0",
  "type": "module",
  "main": "./dist/index.js",
  "module": "./dist/index.mjs",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "import": {
        "types": "./dist/index.d.mts",
        "default": "./dist/index.mjs"
      },
      "require": {
        "types": "./dist/index.d.ts",
        "default": "./dist/index.js"
      }
    },
    "./utils": {
      "import": {
        "types": "./dist/utils.d.mts",
        "default": "./dist/utils.mjs"
      },
      "require": {
        "types": "./dist/utils.d.ts",
        "default": "./dist/utils.js"
      }
    }
  },
  "files": ["dist"],
  "sideEffects": false,
  "publishConfig": {
    "access": "public"
  }
}
```

**为什么 `types` 要放在 `import`/`require` 内部且排在第一位？**

```
exports 的匹配规则是 "第一个匹配胜出"（first match wins）

❌ 错误写法（types 在外层）：
"exports": {
  ".": {
    "types": "./dist/index.d.ts",    // ESM 消费者也拿到 CJS 类型
    "import": "./dist/index.mjs",
    "require": "./dist/index.js"
  }
}

✅ 正确写法（types 在条件内部）：
"exports": {
  ".": {
    "import": {
      "types": "./dist/index.d.mts",  // ESM 消费者拿 ESM 类型
      "default": "./dist/index.mjs"
    },
    "require": {
      "types": "./dist/index.d.ts",   // CJS 消费者拿 CJS 类型
      "default": "./dist/index.js"
    }
  }
}

TypeScript 4.7+ 的 moduleResolution: "bundler" | "node16" 才能正确解析
nested conditions 中的 types 字段。
```

**验证产物正确性：**

```bash
# 使用 publint 检查 package.json 配置
npx publint ./packages/shared

# 使用 arethetypeswrong 检查类型导出
npx @arethetypeswrong/cli ./packages/shared

# 输出示例：
# ✅ ESM import: types correctly resolve to dist/index.d.mts
# ✅ CJS require: types correctly resolve to dist/index.d.ts
# ✅ No dual-package hazard detected
```

---

### hejie Q5.4：什么是 Barrel File 的 Tree Shaking 陷阱？如何在 Monorepo 中避免？

**答案：**

**Barrel File 是指统一导出的 index.ts：**

```typescript
// packages/shared/src/index.ts（Barrel File）
export { formatDate } from './date'
export { formatCurrency } from './currency'
export { heavyParser } from './parser'    // 这个模块很大，有 50KB
export { validateEmail } from './validate'
```

**陷阱场景：**

```typescript
// apps/web/src/page.tsx
import { formatDate } from '@ai-workbench/shared'
// 开发者只用了 formatDate，但...
```

**问题分析：**

```
当 Bundler (Webpack/Rollup/esbuild) 处理 barrel file 时：

1. 解析 @ai-workbench/shared → 找到 dist/index.mjs
2. index.mjs 中 re-export 了所有模块
3. 如果 heavyParser 模块有副作用（顶层代码执行），
   bundler 不敢删除它 → 50KB 被打进最终产物

什么算副作用？
  - 顶层执行的函数调用：const x = init()
  - 顶层 IIFE：(function() { ... })()
  - 修改全局对象：window.xxx = ...
  - import 一个 CSS 文件：import './style.css'
  - 模块顶层的 console.log
```

**解决方案：**

```json
// 方案 1：在 package.json 中声明 sideEffects: false
{
  "name": "@ai-workbench/shared",
  "sideEffects": false
  // 告诉 bundler："这个包的所有模块都没有副作用，可以放心 tree shake"
}

// 如果某些文件确实有副作用，精确声明：
{
  "sideEffects": ["./dist/polyfill.mjs", "**/*.css"]
}
```

```typescript
// 方案 2：使用 /*#__PURE__*/ 标注
export const heavyParser = /*#__PURE__*/ createParser({
  // 告诉 bundler 这个调用是纯函数，未使用时可以安全删除
})
```

```typescript
// 方案 3：避免 barrel file，使用 subpath exports
// package.json
{
  "exports": {
    "./date": {
      "import": "./dist/date.mjs",
      "require": "./dist/date.js"
    },
    "./currency": {
      "import": "./dist/currency.mjs",
      "require": "./dist/currency.js"
    }
  }
}

// 消费者直接深度导入
import { formatDate } from '@ai-workbench/shared/date'
// bundler 永远不会碰到 parser 模块
```

```typescript
// 方案 4：tsup 多入口配置
// tsup.config.ts
export default defineConfig({
  entry: {
    index: 'src/index.ts',
    date: 'src/date.ts',
    currency: 'src/currency.ts',
    parser: 'src/parser.ts',
  },
  format: ['esm', 'cjs'],
  dts: true,
  treeshake: true,
})
```

**验证 Tree Shaking 是否生效：**

```bash
# 方式 1：size-limit
# .size-limit.js
module.exports = [
  {
    path: 'dist/index.mjs',
    import: '{ formatDate }',   // 只测量 formatDate 的引入大小
    limit: '2 KB',
  },
]
npx size-limit

# 方式 2：Webpack Bundle Analyzer
ANALYZE=true npm run build

# 方式 3：esbuild 的 metafile 分析
esbuild app.ts --bundle --metafile=meta.json
# 查看 meta.json 中 outputs 的 inputs 列表，确认 parser.ts 不在其中
```

---

## 七、CI/CD 流水线

### Q7.1：在 Monorepo 中，如何实现 CI 的增量构建，确保只构建和测试受影响的包？

**答案：**

**核心思路：Git diff + 依赖图分析 → 只执行受影响的任务。**

**Turborepo 方式（推荐）：**

```bash
# 只构建自上次 main 分支以来有改动的包（及其下游消费者）
turbo run build --filter='...[origin/main...HEAD]'

# 拆解这个 filter 语法：
# [origin/main...HEAD]  → Git diff 范围
# ...                   → 加上依赖该包的所有下游包

# 示例：
# 改了 packages/hooks/src/useSocket.ts
# 自动推导出受影响的包：
#   hooks → widgets → app
# 只构建这三个包，types/socket/shared 跳过
```

**GitHub Actions 完整配置：**

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

env:
  TURBO_TOKEN: ${{ secrets.TURBO_TOKEN }}
  TURBO_TEAM: ${{ vars.TURBO_TEAM }}

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
        with:
          fetch-depth: 0  # ⚠️ 必须全量 clone，否则 git diff 无法工作

      - name: Setup pnpm
        uses: pnpm/action-setup@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'

      - name: Install dependencies
        run: pnpm install --frozen-lockfile

      - name: Build (incremental)
        run: pnpm turbo run build --filter='...[origin/main...HEAD]'

      - name: Test (incremental)
        run: pnpm turbo run test --filter='...[origin/main...HEAD]'

      - name: Lint (incremental)
        run: pnpm turbo run lint --filter='...[origin/main...HEAD]'

      - name: Type check (incremental)
        run: pnpm turbo run typecheck --filter='...[origin/main...HEAD]'
```

**Nx 方式：**

```bash
# Nx 使用 affected 命令
npx nx affected -t build --base=origin/main --head=HEAD
npx nx affected -t test  --base=origin/main --head=HEAD

# Nx 还会分析非 package.json 的隐式依赖
# 比如 apps/web 的代码中 import 了 packages/shared 的某个文件
# 即使 package.json 没声明依赖，Nx 也能追踪到
```

**进阶：CI 矩阵并行化**

```yaml
jobs:
  # 第一步：确定受影响的包
  detect:
    runs-on: ubuntu-latest
    outputs:
      packages: ${{ steps.filter.outputs.packages }}
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - id: filter
        run: |
          PACKAGES=$(pnpm turbo run build --filter='...[origin/main...HEAD]' --dry-run=json | jq -c '[.tasks[].package] | unique')
          echo "packages=$PACKAGES" >> $GITHUB_OUTPUT

  # 第二步：按包并行测试
  test:
    needs: detect
    if: needs.detect.outputs.packages != '[]'
    strategy:
      matrix:
        package: ${{ fromJson(needs.detect.outputs.packages) }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo run test --filter=${{ matrix.package }}
```

---

### Q7.2：请详细描述 Changesets 从 PR 到 npm 发布的完整自动化工作流。

**答案：**

**整体流程图：**

```
开发者 PR 流程：
┌──────────────────────────────────────────────────────────┐
│ 1. 开发者完成代码修改                                      │
│ 2. 运行 pnpm changeset                                    │
│    → 交互式选择受影响的包                                   │
│    → 选择版本升级类型（patch/minor/major）                   │
│    → 输入变更描述                                           │
│    → 生成 .changeset/random-name.md 文件                    │
│ 3. 提交 PR（代码 + changeset 文件一起提交）                  │
│ 4. CI 检查是否包含 changeset（没有则阻断 PR）                │
└──────────────────────────────────────────────────────────┘
                            ↓ 合并到 main
┌──────────────────────────────────────────────────────────┐
│ GitHub Action (changesets/action) 自动执行：                │
│                                                           │
│ 5. 检测到 .changeset/ 下有待消费的 changeset 文件            │
│ 6. 运行 changeset version                                  │
│    → 根据 changeset 升级相关包的版本号                       │
│    → 自动更新依赖该包的其他包的版本                          │
│    → 生成/更新 CHANGELOG.md                                 │
│    → 删除已消费的 .changeset/*.md 文件                       │
│ 7. 创建一个 "Version Packages" PR                           │
│    → 包含版本号变更 + CHANGELOG 更新                         │
│    → 多个 changeset 会累积在同一个 PR 中                     │
└──────────────────────────────────────────────────────────┘
                            ↓ 维护者合并 Version PR
┌──────────────────────────────────────────────────────────┐
│ 8. GitHub Action 检测到没有待消费的 changeset                │
│ 9. 运行 changeset publish                                   │
│    → npm publish 所有版本号有变更的包                         │
│    → 创建 Git tag（v1.2.3）                                  │
│ 10. 发布完成，npm 上可以看到新版本                            │
└──────────────────────────────────────────────────────────┘
```

**changeset 文件示例：**

```markdown
<!-- .changeset/brave-dolphins-sing.md -->
---
"@ai-workbench/hooks": minor
"@ai-workbench/widgets": patch
---

feat(hooks): add useCollaboration hook for real-time editing

The widgets package is patched because it consumes the new hook internally.
```

**GitHub Action 配置：**

```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    branches: [main]

concurrency: ${{ github.workflow }}-${{ github.ref }}

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: pnpm/action-setup@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'
          registry-url: 'https://registry.npmjs.org'

      - run: pnpm install --frozen-lockfile

      - run: pnpm turbo run build

      - name: Create Release PR or Publish
        uses: changesets/action@v1
        with:
          version: pnpm changeset version
          publish: pnpm changeset publish
          title: 'chore: version packages'
          commit: 'chore: version packages'
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NPM_TOKEN: ${{ secrets.NPM_TOKEN }}
```

**Changesets 配置文件：**

```json
// .changeset/config.json
{
  "$schema": "https://unpkg.com/@changesets/config@3.0.0/schema.json",
  "changelog": [
    "@changesets/changelog-github",
    { "repo": "your-org/your-repo" }
  ],
  "commit": false,
  "fixed": [],
  "linked": [
    ["@ai-workbench/hooks", "@ai-workbench/widgets"]
  ],
  "access": "public",
  "baseBranch": "main",
  "updateInternalDependencies": "patch",
  "ignore": ["web", "docs"]
}
```

**配置字段解读：**

```
"linked": [["hooks", "widgets"]]
  → 这两个包的版本号保持同步，一个升 minor 另一个也升 minor

"fixed": [["core", "types"]]
  → 更强的锁定，两个包永远是同一个版本号

"updateInternalDependencies": "patch"
  → 当 hooks 升版时，依赖它的 widgets 自动 bump patch
  → widgets 的 package.json 中 hooks 的版本号自动更新

"ignore": ["web", "docs"]
  → 私有应用不参与 npm 发布
```

**Canary 预发布流程：**

```bash
# 从 PR 的 CI 中发布 canary 版本，供提前验证
# 版本号示例：1.2.3-canary.20240115.abc1234

# .github/workflows/canary.yml
- name: Publish Canary
  run: |
    pnpm changeset version --snapshot canary
    pnpm changeset publish --tag canary --no-git-tag
  env:
    NPM_TOKEN: ${{ secrets.NPM_TOKEN }}

# 消费者可以安装：
# npm install @ai-workbench/hooks@canary
```

---

### Q7.3：Monorepo 中的 Docker 构建如何优化？`turbo prune` 是什么？

**答案：**

**问题：** Monorepo 可能有 20+ 个包，但 Docker 镜像只需要部署 `apps/web` 一个应用。如果把整个 Monorepo COPY 进去，镜像体积巨大且缓存失效频繁。

**turbo prune 的作用：** 从 Monorepo 中裁剪出某个包及其依赖的最小子集。

```bash
turbo prune web --docker

# 生成 out/ 目录：
out/
├── json/                    # 第一阶段：只有 package.json 和 lockfile
│   ├── package.json
│   ├── pnpm-lock.yaml
│   └── packages/
│       ├── hooks/package.json
│       ├── shared/package.json
│       └── types/package.json
├── full/                    # 第二阶段：完整源码（只含 web 及其依赖）
│   ├── packages/
│   │   ├── hooks/src/...
│   │   ├── shared/src/...
│   │   └── types/src/...
│   └── apps/
│       └── web/src/...
└── pnpm-lock.yaml           # 裁剪后的 lockfile（只含需要的依赖）
```

**优化后的多阶段 Dockerfile：**

```dockerfile
# ============ Stage 1: Prune ==============
FROM node:20-alpine AS pruner
RUN corepack enable && corepack prepare pnpm@9 --activate
WORKDIR /app
COPY . .
RUN pnpm turbo prune web --docker

# ============ Stage 2: Install ==============
FROM node:20-alpine AS installer
RUN corepack enable && corepack prepare pnpm@9 --activate
WORKDIR /app

# 先只 COPY package.json 文件 → 依赖不变时这层缓存命中
COPY --from=pruner /app/out/json/ .
RUN pnpm install --frozen-lockfile

# 再 COPY 源码 → 代码变更只重新构建，不重新 install
COPY --from=pruner /app/out/full/ .
RUN pnpm turbo run build --filter=web

# ============ Stage 3: Run ==============
FROM node:20-alpine AS runner
WORKDIR /app

RUN addgroup --system --gid 1001 nodejs
RUN adduser  --system --uid 1001 appuser

# 只 COPY 运行时需要的产物
COPY --from=installer /app/apps/web/.next/standalone ./
COPY --from=installer /app/apps/web/.next/static ./apps/web/.next/static
COPY --from=installer /app/apps/web/public ./apps/web/public

USER appuser
EXPOSE 3000
ENV PORT=3000
CMD ["node", "apps/web/server.js"]
```

**为什么分两次 COPY（json → full）？**

```
Docker 的缓存机制是按层（layer）的：

Layer 1: COPY json/ → 只有 package.json 变了才失效
Layer 2: RUN pnpm install → 只有依赖变了才重新执行（最慢的步骤）
Layer 3: COPY full/ → 代码变了才失效
Layer 4: RUN turbo build → 代码变了才重新构建

如果一次性 COPY：
Layer 1: COPY . → 任何文件变了都失效
Layer 2: RUN pnpm install → 每次都重新执行 ← 浪费 3-5 分钟！

分两次 COPY 可以让 90% 的构建跳过依赖安装步骤。
```

---

## 九、包的 `package.json` 工程细节

### Q9.1：请解释 `exports` 字段的条件导出（Conditional Exports），以及它与 `main`、`module`、`types` 的关系和优先级。

**答案：**

**字段演进历史：**

```
Node.js CJS 时代：
  "main": "./dist/index.js"        → require() 的入口

Bundler 时代（Webpack/Rollup）：
  "module": "./dist/index.mjs"     → bundler 优先使用 ESM
  "main": "./dist/index.js"        → 兜底 CJS

TypeScript 时代：
  "

## 来自你的消息:
继续回复


## 来自 BrainMaker 的消息:
# Monorepo 开源级别项目面试题与答案（维度 5、7、9、10 续）

---

## 五、构建与产物（续）

### Q5.2（续）

**完整的缓存命中流程：**

```
开发者执行 turbo run build --filter=widgets

1. 计算 widgets:build 的 hash → abc123
2. 查本地缓存 → node_modules/.cache/turbo/abc123
   ├── 命中 → 直接还原 dist/ 目录 + 回放终端日志，显示 "FULL TURBO"
   └── 未命中 → 继续
3. 查远程缓存 → https://vercel.com/api/turbo/artifacts/abc123
   ├── 命中 → 下载产物压缩包，解压到 dist/，写入本地缓存
   └── 未命中 → 继续
4. 真正执行构建任务
5. 构建完成后：
   ├── 打包 outputs（dist/**）为压缩包
   ├── 以 abc123 为 key 写入本地缓存
   └── 上传到远程缓存
```

**配置远程缓存：**

```bash
# Vercel 官方远程缓存
npx turbo login
npx turbo link

# 自建远程缓存（开源方案）
# ducktors/turborepo-remote-cache（兼容 Turbo 协议的 Node 服务）
TURBO_API=https://my-cache.internal.com \
TURBO_TOKEN=xxx \
TURBO_TEAM=my-team \
turbo run build
```

**turbo.json 中的 inputs/outputs 精细控制：**

```json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "inputs": [
        "src/**",
        "tsconfig.json",
        "tsconfig.build.json",
        "package.json",
        "!src/**/*.test.ts",      // 排除测试文件，测试改动不影响构建缓存
        "!src/**/*.stories.tsx"    // 排除 storybook 文件
      ],
      "outputs": ["dist/**"],
      "env": ["NODE_ENV", "API_BASE_URL"],  // 环境变量参与 hash
      "passThroughEnv": ["CI"]              // 透传但不参与 hash
    }
  }
}
```

**缓存失效的常见原因：**

| 原因 | 说明 | 解决方式 |
|------|------|----------|
| `inputs` 配置过宽 | 默认包含所有文件，改个 README 也会失效 | 精确指定 `src/**`，排除无关文件 |
| 环境变量未声明 | `env` 中没有列出影响构建的变量 | 在 `env` 中显式声明 |
| lockfile 变化 | 装了无关的依赖导致 lockfile 变化 | 合理分批安装依赖 |
| 上游包的 hash 变了 | 底层 types 包改了一个注释 | types 包也精确配置 inputs |
| turbo 版本升级 | hash 算法变化导致全量失效 | 团队统一 turbo 版本 |

**监控缓存效率：**

```bash
# 查看缓存命中情况
turbo run build --summarize
# 生成 .turbo/runs/<id>.json，包含每个任务的 hash、命中状态、耗时

# 干跑模式，只看缓存状态不执行
turbo run build --dry=json
```

---

### Q5.3：如何保证发布的 npm 包能被正确 Tree Shaking？barrel file（`index.ts` 统一导出）有什么陷阱？

**答案：**

**Tree Shaking 生效的三个前提：**

```json
// package.json
{
  "name": "@ai-workbench/widgets",
  "module": "dist/index.mjs",           // ① 提供 ESM 格式产物
  "sideEffects": false,                  // ② 声明无副作用
  "exports": {
    ".": {
      "import": "./dist/index.mjs",
      "require": "./dist/index.cjs"
    }
  }
}
```

```
③ 消费者的打包工具支持 Tree Shaking（webpack 5+ / Rollup / esbuild / Vite）
```

**Barrel File 陷阱深度解析：**

```typescript
// packages/widgets/src/index.ts（barrel file）
export { Button } from './Button'
export { Modal } from './Modal'
export { Table } from './Table'        // Table 内部 import 了 lodash
export { Chart } from './Chart'        // Chart 内部 import 了 d3
export { RichEditor } from './Editor'  // Editor 内部 import 了 prosemirror
```

```typescript
// apps/web/src/App.tsx
import { Button } from '@ai-workbench/widgets'
// 你只用了 Button，但发生了什么？
```

**问题链：**

```
1. 打包工具看到 import { Button } from '@ai-workbench/widgets'
2. 解析 widgets/dist/index.mjs
3. index.mjs 中 re-export 了 Button, Modal, Table, Chart, RichEditor
4. 要判断其他导出是否有副作用：
   ├── 如果 sideEffects: false → 安全移除未使用的导出 ✅
   └── 如果某个模块有副作用（如 CSS import、全局注册）→ 无法移除 ❌
5. 即使标记了 sideEffects: false，模块初始化代码仍会被分析：
   - Table.tsx 顶层调用了 lodash.merge → 打包工具无法确定是否有副作用 → 保守保留
   - Chart.tsx 顶层 import 了 d3 并调用了 d3.select → 被保留
```

**实际测量：**

```bash
# 安装 size-limit 量化分析
npx size-limit --why
# 发现：只用了 Button（2KB），但产物包含了 d3（200KB）
```

**解决方案：**

```
方案 1：Subpath Exports（推荐）
```

```json
// package.json
{
  "exports": {
    ".": "./dist/index.mjs",
    "./button": "./dist/button.mjs",
    "./modal": "./dist/modal.mjs",
    "./table": "./dist/table.mjs",
    "./chart": "./dist/chart.mjs"
  }
}
```

```typescript
// 消费者直接引用子路径，完全绕过 barrel file
import { Button } from '@ai-workbench/widgets/button'
```

```
方案 2：构建工具配置多入口输出
```

```typescript
// tsup.config.ts
export default defineConfig({
  entry: {
    index: 'src/index.ts',
    button: 'src/Button/index.ts',
    modal: 'src/Modal/index.ts',
    table: 'src/Table/index.ts',
    chart: 'src/Chart/index.ts',
  },
  format: ['esm', 'cjs'],
  splitting: true,        // 共享代码自动拆分为 chunk
  treeshake: true,
  dts: true,
})
```

```
方案 3：标记精确的 sideEffects
```

```json
{
  "sideEffects": [
    "*.css",
    "./src/polyfills.ts"
  ]
}
```

```
方案 4：避免 barrel file 的顶层副作用
```

```typescript
// ❌ Bad: Table.tsx 顶层执行了副作用
import { merge } from 'lodash-es'
const defaultConfig = merge({}, baseConfig, overrides) // 顶层执行

// ✅ Good: 延迟到函数调用时执行
import { merge } from 'lodash-es'
function getDefaultConfig() {
  return merge({}, baseConfig, overrides)
}
```

---

### Q5.4：一个组件库同时需要支持 ESM 和 CJS 输出，在 Monorepo 中如何配置？dual package hazard 是什么？

**答案：**

**构建配置（tsup）：**

```typescript
// packages/widgets/tsup.config.ts
import { defineConfig } from 'tsup'

export default defineConfig({
  entry: ['src/index.ts'],
  format: ['esm', 'cjs'],    // 同时输出两种格式
  dts: true,                  // 生成 .d.ts
  splitting: false,
  sourcemap: true,
  clean: true,
  external: ['react', 'react-dom'],  // 外部化 peer dependencies
  outExtension({ format }) {
    return {
      js: format === 'esm' ? '.mjs' : '.cjs',  // 明确的文件扩展名
    }
  },
})
```

**package.json 双格式导出：**

```json
{
  "name": "@ai-workbench/widgets",
  "type": "module",
  "main": "./dist/index.cjs",
  "module": "./dist/index.mjs",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.mjs",
      "require": "./dist/index.cjs",
      "default": "./dist/index.mjs"
    },
    "./package.json": "./package.json"
  },
  "files": ["dist", "README.md"]
}
```

**Dual Package Hazard 解释：**

```
问题场景：一个包同时提供 ESM 和 CJS 版本，Node.js 可能加载了两份实例

  App (ESM)
    ├── import widget from '@ai-workbench/widgets'  → 加载 dist/index.mjs
    └── dependency-X (CJS)
         └── require('@ai-workbench/widgets')       → 加载 dist/index.cjs

结果：
  - 内存中存在两份 widgets 代码
  - 如果 widgets 内部有模块级状态（单例、缓存、Map），两份实例的状态互相隔离
  - instanceof 检查失败（ESM 的 class 实例 !== CJS 的 class）
  - React Context 无法跨格式共享
```

**解决方案：**

```typescript
// 方案 1：CJS 入口作为 ESM 的包装器（推荐）
// dist/index.cjs
'use strict'
// 不放任何实际逻辑，只做转发
module.exports = require('./index.shared.cjs')

// dist/index.mjs
// 也引用同一份共享实现
export { default } from './index.shared.cjs'
// 这样无论从 ESM 还是 CJS 加载，都指向同一份代码

// 方案 2：纯无状态包，不受影响
// 如果包是纯函数（无模块级状态），dual package hazard 无实际影响

// 方案 3：显式声明只支持 ESM
{
  "type": "module",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "default": "./dist/index.mjs"
    }
  }
  // 不提供 require 条件 → CJS 消费者会报错
}
```

---

## 七、CI/CD 流水线

### Q7.1：如何在 CI 中实现"只构建和测试受影响的包"？请写出完整的 GitHub Actions 配置。

**答案：**

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

# 同一个 PR 的多次 push，自动取消前一次 CI
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true

env:
  TURBO_TOKEN: ${{ secrets.TURBO_TOKEN }}
  TURBO_TEAM: ${{ vars.TURBO_TEAM }}

jobs:
  # ========== 阶段 1：变更检测 ==========
  detect-changes:
    runs-on: ubuntu-latest
    outputs:
      affected: ${{ steps.filter.outputs.changes }}
      has-app-changes: ${{ steps.filter.outputs.app }}
      has-pkg-changes: ${{ steps.filter.outputs.packages }}
    steps:
      - uses: actions/checkout@v4
      - uses: dorny/paths-filter@v3
        id: filter
        with:
          filters: |
            app:
              - 'apps/**'
            packages:
              - 'packages/**'
            config:
              - 'turbo.json'
              - 'pnpm-lock.yaml'
              - 'tsconfig.base.json'

  # ========== 阶段 2：Lint + Type Check + Build + Test ==========
  quality:
    needs: detect-changes
    if: needs.detect-changes.outputs.has-pkg-changes == 'true' || needs.detect-changes.outputs.has-app-changes == 'true'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0   # 需要完整 git 历史来计算 diff

      - uses: pnpm/action-setup@v4
        with:
          version: 9

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'

      - name: Install dependencies
        run: pnpm install --frozen-lockfile

      # 利用 Turborepo 的 --filter 只处理受影响的包
      - name: Lint (affected only)
        run: pnpm turbo lint --filter='...[origin/main...HEAD]'
        # [...] 语法：只选择从 main 到 HEAD 之间有文件变动的包

      - name: Type Check (affected only)
        run: pnpm turbo typecheck --filter='...[origin/main...HEAD]'

      - name: Build (affected only)
        run: pnpm turbo build --filter='...[origin/main...HEAD]'
        # 注意：这里会自动包含受影响包的上游依赖

      - name: Test (affected only)
        run: pnpm turbo test --filter='...[origin/main...HEAD]'

      - name: Upload coverage
        if: always()
        uses: codecov/codecov-action@v4
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
          flags: unit
          directory: ./coverage

  # ========== 阶段 3：E2E 测试（只在 app 变更时运行）==========
  e2e:
    needs: [detect-changes, quality]
    if: needs.detect-changes.outputs.has-app-changes == 'true'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
        with:
          version: 9
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'

      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo build --filter=web...  # 构建 web 及其所有依赖
      - run: pnpm --filter=web exec playwright install --with-deps
      - run: pnpm --filter=web test:e2e

      - uses: actions/upload-artifact@v4
        if: failure()
        with:
          name: playwright-report
          path: apps/web/playwright-report/

  # ========== 阶段 4：包体积检查 ==========
  bundle-size:
    needs: quality
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
        with:
          version: 9
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'

      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo build --filter='...[origin/main...HEAD]'

      - name: Check bundle size
        run: pnpm --filter='...[origin/main...HEAD]' exec size-limit
```

**Turbo `--filter` 语法详解（高频考点）：**

```bash
# 只构建 widgets 包
turbo build --filter=@ai-workbench/widgets

# 构建 widgets 及其所有下游依赖
turbo build --filter=@ai-workbench/widgets...

# 构建 widgets 及其所有上游依赖（依赖它的包）
turbo build --filter=...@ai-workbench/widgets

# 只构建 apps/ 目录下的包
turbo build --filter='./apps/*'

# 只构建自 main 分支以来有变更的包
turbo build --filter='[origin/main...HEAD]'

# 构建自 main 以来变更的包 + 它们的下游依赖
turbo build --filter='...[origin/main...HEAD]'

# 组合多个 filter
turbo build --filter=@ai-workbench/widgets --filter=@ai-workbench/hooks
```

---

### Q7.2：描述 Changesets 自动发布的完整工作流，从开发者提交 PR 到 npm 发布的全流程。

**答案：**

**第一步：开发者在 PR 中添加 changeset**

```bash
# 在功能分支上
pnpm changeset

# 交互式选择：
# 1. 哪些包被本次变更影响？→ 选择 @ai-workbench/widgets
# 2. 版本类型？→ minor（新功能）
# 3. 变更描述？→ "新增 DatePicker 组件，支持范围选择"

# 生成文件：
# .changeset/brave-lions-dance.md
```

```markdown
<!-- .changeset/brave-lions-dance.md -->
---
"@ai-workbench/widgets": minor
---

新增 DatePicker 组件，支持范围选择
```

**第二步：PR 合并后，Changesets Bot 自动创建 Release PR**

```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    branches: [main]

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: pnpm/action-setup@v4
        with:
          version: 9

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'
          registry-url: 'https://registry.npmjs.org'

      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo build

      - name: Create Release PR or Publish
        uses: changesets/action@v1
        with:
          version: pnpm changeset version    # 消费 changeset，更新版本号
          publish: pnpm changeset publish     # 发布到 npm
          title: 'chore: release packages'
          commit: 'chore: release packages'
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NPM_TOKEN: ${{ secrets.NPM_TOKEN }}
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

**完整时序：**

```
Day 1: 开发者提交 PR（含 .changeset/brave-lions-dance.md）
         ↓
Day 2: PR 审核通过，合并到 main
         ↓
Day 2: release.yml 触发
         ↓
       Changesets Action 检测到 .changeset/ 目录有文件
         ↓
       自动创建 "Version Packages" PR：
         ├── 删除 .changeset/brave-lions-dance.md
         ├── 修改 packages/widgets/package.json: "1.2.0" → "1.3.0"
         ├── 修改依赖 widgets 的包的 package.json（依赖版本同步更新）
         ├── 更新 packages/widgets/CHANGELOG.md
         └── PR 标题："chore: release packages"
         ↓
Day 3: 维护者审核 Version Packages PR，合并
         ↓
       release.yml 再次触发
         ↓
       此时 .changeset/ 目录为空，Changesets Action 执行 publish：
         ├── pnpm turbo build（全量构建）
         ├── pnpm changeset publish
         │    ├── npm publish @ai-workbench/widgets@1.3.0
         │    ├── npm publish @ai-workbench/react-hooks@1.1.1（如果被联动升版）
         │    └── 为每个包创建 Git Tag: @ai-workbench/widgets@1.3.0
         └── 自动创建 GitHub Release（附 CHANGELOG 内容）
```

**预发布版本（canary/snapshot）：**

```yaml
# .github/workflows/canary.yml
name: Canary Release

on:
  pull_request:
    types: [labeled]

jobs:
  canary:
    if: contains(github.event.label.name, 'canary')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
        with:
          version: 9
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          registry-url: 'https://registry.npmjs.org'

      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo build

      # Snapshot 发布：不修改 package.json，临时版本号
      - name: Publish Canary
        run: |
          pnpm changeset version --snapshot canary
          pnpm changeset publish --tag canary --no-git-tag
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}

      # 在 PR 评论中告知安装方式
      - uses: actions/github-script@v7
        with:
          script: |
            github.rest.issues.createComment({
              owner: context.repo.owner,
              repo: context.repo.repo,
              issue_number: context.issue.number,
              body: '🐤 Canary published!
```
pnpm add @ai-workbench/widgets@canary
```'
            })
```

---

### Q7.3：Monorepo 中的应用如何用 Docker 部署？`turbo prune` 是什么？为什么不能直接 COPY 整个仓库？

**答案：**

**为什么不能直接 COPY 整个仓库：**

```dockerfile
# ❌ 错误做法
FROM node:20-slim
COPY . /app
WORKDIR /app
RUN pnpm install
RUN pnpm turbo build --filter=api
CMD ["node", "apps/api/dist/index.js"]

# 问题：
# 1. Docker 镜像包含所有包的源码和依赖（可能 2GB+）
# 2. apps/web 的 React 依赖也被安装了
# 3. 任何文件变动都会导致 Docker 缓存失效，从头安装依赖
# 4. 安全风险：前端密钥等不该出现在后端镜像中
```

**`turbo prune` 原理：**

```bash
turbo prune @ai-workbench/api --docker

# 生成：
out/
├── json/                    # 只包含 api 及其依赖的 package.json
│   ├── package.json         # 根 package.json
│   ├── pnpm-lock.yaml       # 裁剪后的 lockfile（只有必要的依赖）
│   ├── pnpm-workspace.yaml
│   └── packages/
│       ├── socket/
│       │   └── package.json
│       ├── types/
│       │   └── package.json
│       └── shared/
│           └── package.json
├── full/                    # 只包含 api 及其依赖的完整源码
│   ├── apps/api/
│   ├── packages/socket/
│   ├── packages/types/
│   └── packages/shared/
└── (不包含 apps/web, packages/widgets, packages/react-hooks)
```

**优化后的 Dockerfile（多阶段构建）：**

```dockerfile
# ========== Stage 1: 裁剪 Monorepo ==========
FROM node:20-slim AS pruner
RUN corepack enable
WORKDIR /app
COPY . .
RUN turbo prune @ai-workbench/api --docker

# ========== Stage 2: 安装依赖 ==========
FROM node:20-slim AS installer
RUN corepack enable
WORKDIR /app

# 先只 COPY package.json 和 lockfile（利用 Docker 层缓存）
COPY --from=pruner /app/out/json/ .
RUN pnpm install --frozen-lockfile

# 再 COPY 源码（源码变化不影响依赖安装层的缓存）
COPY --from=pruner /app/out/full/ .
RUN pnpm turbo build --filter=@ai-workbench/api

# ========== Stage 3: 生产运行 ==========
FROM node:20-slim AS runner
RUN corepack enable
WORKDIR /app

ENV NODE_ENV=production

# 只安装生产依赖
COPY --from=pruner /app/out/json/ .
RUN pnpm install --frozen-lockfile --prod

# 只复制构建产物
COPY --from=installer /app/apps/api/dist ./apps/api/dist
COPY --from=installer /app/packages/socket/dist ./packages/socket/dist
COPY --from=installer /app/packages/shared/dist ./packages/shared/dist

USER node
EXPOSE 3001
CMD ["node", "apps/api/dist/index.js"]
```

**各阶段镜像大小对比：**

| 方式 | 镜像大小 |
|------|----------|
| 直接 COPY 整个仓库 | ~2.1 GB |
| turbo prune + 多阶段构建 | ~180 MB |
| + distroless 基础镜像 | ~95 MB |

---

## 九、`package.json` 工程细节

### Q9.1：详细解释 `exports` 字段的条件导出机制，它和 `main`/`module`/`types` 有什么关系？为什么需要同时保留？

**答案：**

**`exports` 是 Node.js 12.11+ 引入的现代包入口声明，它是 `main` 的超集和替代者：**

```json
{
  "name": "@ai-workbench/widgets",
  "type": "module",

  // ===== 旧字段（向后兼容）=====
  "main": "./dist/index.cjs",       // Node CJS 入口（Node <12.11）
  "module": "./dist/index.mjs",     // ESM 入口（非标准，webpack/Rollup 识别）
  "types": "./dist/index.d.ts",     // TypeScript 入口（TS <4.7）

  // ===== 新字段（现代工具优先使用）=====
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",     // TS 类型（必须放第一个！）
      "import": "./dist/index.mjs",     // ESM: import x from 'pkg'
      "require": "./dist/index.cjs",    // CJS: const x = require('pkg')
      "default": "./dist/index.mjs"     // 兜底
    },
    "./button": {
      "types": "./dist/button.d.ts",
      "import": "./dist/button.mjs",
      "require": "./dist/button.cjs"
    },
    "./styles": {
      "import": "./dist/styles.css",    // CSS 也可以通过 exports 暴露
      "require": "./dist/styles.css"
    },
    "./package.json": "./package.json"  // 允许 import pkg from 'pkg/package.json'
  }
}
```

**条件解析优先级（从上到下匹配，第一个命中即停止）：**

```
Node.js ESM (import):  types → import → default
Node.js CJS (require): types → require → default
Webpack 5:             types → import → require → default
TypeScript:            types → import → require → default
Vite:                  types → import → default

⚠️ "types" 必须放在每个条件块的第一行！
   TypeScript 按声明顺序匹配，如果 types 在 import 后面，
   在 "moduleResolution": "bundler" 下可能找不到类型。
```

**为什么需要同时保留旧字段：**

```
工具                    读取的字段
──────────────────────────────────
Node.js 18+            exports（优先）→ main
Node.js 12-16          main
Webpack 5              exports → module → main
Webpack 4              module → main

## 来自你的消息:
所以pnpm 到底怎么做Monorepo，怎么做版本控制，请给我一个简要的实操示意


## 来自 BrainMaker 的消息:
# pnpm Monorepo 实操指南

## 一、初始化 Monorepo

### 1. 创建项目结构

```bash
mkdir my-monorepo && cd my-monorepo
pnpm init
```

### 2. 声明工作空间

```yaml
# pnpm-workspace.yaml（项目根目录，必须有这个文件）
packages:
  - "packages/*"
  - "apps/*"
```

### 3. 根目录 package.json

```json
{
  "name": "my-monorepo",
  "private": true,
  "scripts": {
    "build": "pnpm -r run build",
    "dev": "pnpm -r run dev",
    "lint": "pnpm -r run lint"
  }
}
```

### 4. 限制只能用 pnpm

```json
// 根 package.json 追加
{
  "packageManager": "pnpm@9.15.0",
  "engines": {
    "node": ">=18"
  }
}
```

```ini
# .npmrc（根目录）
strict-peer-dependencies=false
auto-install-peers=true
```

---

## 二、创建子包

```bash
# 手动创建目录
mkdir -p packages/shared packages/ui apps/web
```

```json
// packages/shared/package.json
{
  "name": "@my-org/shared",
  "version": "1.0.0",
  "main": "dist/index.js",
  "types": "dist/index.d.ts",
  "scripts": {
    "build": "tsc",
    "dev": "tsc --watch"
  }
}
```

```json
// packages/ui/package.json
{
  "name": "@my-org/ui",
  "version": "1.0.0",
  "main": "dist/index.js",
  "dependencies": {
    "@my-org/shared": "workspace:*"
  }
}
```

```json
// apps/web/package.json
{
  "name": "@my-org/web",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "@my-org/shared": "workspace:*",
    "@my-org/ui": "workspace:*"
  }
}
```

> **核心语法：`"workspace:*"` 表示引用本地工作空间的包，发布时 pnpm 会自动替换成真实版本号。**

---

## 三、日常操作命令

```bash
# ========== 安装依赖 ==========

# 给根目录装开发依赖（所有包共享的工具）
pnpm add -Dw typescript eslint prettier

# 给指定包装依赖
pnpm add lodash --filter @my-org/shared

# 给指定包装开发依赖
pnpm add -D vitest --filter @my-org/ui

# 包之间互相引用（自动写入 workspace:*）
pnpm add @my-org/shared --filter @my-org/ui

# 全量安装
pnpm install

# ========== 执行脚本 ==========

# 所有包执行 build（-r = recursive 递归）
pnpm -r run build

# 只跑某个包
pnpm --filter @my-org/shared run build

# 某个包及其所有依赖一起构建（... 语法）
pnpm --filter @my-org/web... run build

# 只跑某个包的下游消费者
pnpm --filter ...@my-org/shared run build
```

**filter 语法速查：**

```
--filter @my-org/web        只选这个包
--filter @my-org/web...     这个包 + 它的所有上游依赖
--filter ...@my-org/shared  这个包 + 所有依赖它的下游包
--filter "./packages/*"     匹配目录
--filter {packages/shared}  按目录路径选
```

---

## 四、版本控制与发布

### 方案 A：Changesets（推荐，社区主流）

```bash
# 1. 安装
pnpm add -Dw @changesets/cli
pnpm changeset init
```

```json
// .changeset/config.json（init 后自动生成，按需调整）
{
  "changelog": "@changesets/cli/changelog",
  "commit": false,
  "fixed": [],
  "linked": [["@my-org/shared", "@my-org/ui"]],
  "access": "public",
  "baseBranch": "main",
  "updateInternalDependencies": "patch"
}
```

**关键配置解释：**

| 字段 | 作用 |
|------|------|
| `linked` | 组内的包版本号保持一致（改一个全升） |
| `fixed` | 比 linked 更严格，版本号永远相同 |
| `access` | `"public"` 发到 npm 公开；`"restricted"` 私有 |
| `updateInternalDependencies` | 上游包升版时，下游依赖声明自动升 patch |

**日常工作流（三步走）：**

```bash
# 第 1 步：开发完功能后，记录变更
pnpm changeset
# 交互式提示：
#   选择哪些包有变更 → @my-org/shared
#   选择版本类型 → patch / minor / major
#   输入变更描述 → "fix: 修复日期格式化的时区问题"
# 结果：在 .changeset/ 下生成一个 markdown 文件

# 第 2 步：发版前，消费所有 changeset，更新版本号 + CHANGELOG
pnpm changeset version
# 这一步会：
#   - 删除 .changeset/ 中的临时文件
#   - 更新各包的 package.json version
#   - 更新各包的 CHANGELOG.md
#   - 如果 @my-org/ui 依赖了 @my-org/shared，也自动更新依赖版本

# 第 3 步：发布到 npm
pnpm changeset publish
# 等价于对每个有新版本的包执行 npm publish
```

**生成的 changeset 临时文件长这样：**

```markdown
<!-- .changeset/brave-dogs-fly.md（自动生成的随机文件名）-->
---
"@my-org/shared": patch
---

fix: 修复日期格式化的时区问题
```

**CI 自动化（GitHub Actions）：**

```yaml
# .github/workflows/release.yml
name: Release
on:
  push:
    branches: [main]

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: "pnpm"

      - run: pnpm install --frozen-lockfile
      - run: pnpm -r run build

      - name: Create Release PR or Publish
        uses: changesets/action@v1
        with:
          publish: pnpm changeset publish
          version: pnpm changeset version
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NPM_TOKEN: ${{ secrets.NPM_TOKEN }}
```

> **这个 Action 的行为：**
> - 如果有待消费的 changeset → 自动创建/更新一个 "Version Packages" PR，里面包含版本号和 CHANGELOG 的变更
> - 如果没有待消费的 changeset（说明 PR 已合并）→ 自动执行 publish

---

### 方案 B：简单场景——统一版本，手动管理

如果不发 npm，只是内部项目，可以简化：

```json
// 根 package.json
{
  "scripts": {
    "version:patch": "pnpm -r exec -- pnpm version patch --no-git-tag-version",
    "version:minor": "pnpm -r exec -- pnpm version minor --no-git-tag-version"
  }
}
```

但不推荐，项目稍大就会乱。

---

## 五、完整项目结构总览

```
my-monorepo/
├── .changeset/
│   └── config.json
├── .github/
│   └── workflows/
│       └── release.yml
├── packages/
│   ├── shared/
│   │   ├── src/
│   │   │   └── index.ts
│   │   ├── package.json        ← name: @my-org/shared
│   │   └── tsconfig.json
│   └── ui/
│       ├── src/
│       │   └── index.ts
│       ├── package.json        ← depends on @my-org/shared: "workspace:*"
│       └── tsconfig.json
├── apps/
│   └── web/
│       ├── src/
│       ├── package.json        ← depends on shared + ui: "workspace:*"
│       └── tsconfig.json
├── package.json                ← private: true, 根配置
├── pnpm-workspace.yaml         ← 声明 packages/* 和 apps/*
├── pnpm-lock.yaml              ← 唯一的 lockfile（整个 repo 共享）
├── .npmrc
└── tsconfig.base.json          ← 所有包继承的 TS 基础配置
```

---

## 六、关键概念速记

| 概念 | 说明 |
|------|------|
| `pnpm-workspace.yaml` | 声明哪些目录是工作空间包 |
| `workspace:*` | 引用本地包，发布时自动替换为真实版本 |
| `workspace:^` | 同上，但替换为 `^1.2.3` 形式（推荐库包使用） |
| `pnpm -r` | 递归对所有包执行命令 |
| `pnpm --filter` | 精确选择要操作的包 |
| `pnpm-lock.yaml` | 全局唯一锁文件，保证所有包依赖一致 |
| Changesets | 版本管理工具，记录变更 → 升版本 → 发布 三步走 |

**一句话总结：`pnpm-workspace.yaml` 定义结构，`workspace:*` 连接包，`--filter` 精准操作，`changesets` 管理版本发布。**