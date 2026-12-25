---
name: ruejs-design
description: 在 RueJS 项目中使用 Rue Design（@rue-js/design）开发或修改 TSX 界面时，按组件查询导入、属性、受控状态和事件签名。
---

# Rue Design · 0.9.23

- 已知组件名，直接读 `references/<英文组件名>.md`，例如 [Table](references/Table.md)。只查参数或行为时读到「示例」为止。需要实现时再看末尾的独立 TSX 示例。
- 需要选型时看[组件索引](references/index.md)。多个组件先按名称确定所需文件，避免整目录加载。
- 仅需导入时直接用 `import { Button, Input } from '@rue-js/design'`。单组件也可从子路径默认导入，如 `import InputNumber from '@rue-js/design/input-number'`。
- 抽屉查 [DrawerSidebar](references/DrawerSidebar.md)，主题与 ConfigProvider 查 [ThemeController](references/ThemeController.md)，时间范围查 [TimePicker](references/TimePicker.md)。

## 组合页面

- 服务端列表从 [Table](references/Table.md) 开始。内置分页会切分传入行，接口已分页时使用独立 [Pagination](references/Pagination.md)。
- 编辑弹窗先看 [Form](references/Form.md) 的字段绑定与提交，再看 [Modal](references/Modal.md) 的异步关闭。只为涉及的控件补读事件签名。
- 只允许既有选项用 [Select](references/Select.md)，可自由输入用 [AutoComplete](references/AutoComplete.md)。树形候选用 [TreeSelect](references/TreeSelect.md)。

## 写法

示例均含导入与入口，可单独做类型检查。状态用 `import { ref } from '@rue-js/rue'`，例如 `const open = ref(false)`。业务回调由父组件传入。受控时在对应回调写回 `.value`，只给初值时按组件选用 defaultValue、defaultChecked 或 defaultOpen 等初值属性。Input.onInput 接收原生事件，Select.onValueChange 接收选择结果，Toggle.onChange 接收布尔值。参数表为常用签名摘要，仅标注已核实的默认值。

## 缺少细节时

优先核对项目安装版本的 `@rue-js/design/<子路径>` 类型，抽屉和主题分别用 `drawer-sidebar`、`theme`。仅当类型不能解释行为时，再定位 RueJS 仓库的 `packages/rue-design/src/components/<子路径>/index.tsx` 相关函数。样式沿用项目 Tailwind 和 daisyUI 配置。
