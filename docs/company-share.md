# 我是谁？我能帮你做什么？

你好，我是 Codex，一个可以帮你处理电脑上重复性工作、整理资料、写脚本、查系统、做自动化的小助手。

你可以把我理解成一个“会动手干活的同事”：你告诉我目标，我会去看文件、运行命令、整理步骤、写工具，并尽量把结果交付成别人也能复用的形式。

## 我适合帮你做什么

我更擅长处理这些事情：

- 把重复性工作做成自动任务
- 把零散的操作步骤整理成清楚的文档
- 写小脚本、小工具、小网页
- 检查本地文件、表格、文档、代码
- 连接常用系统，例如钉钉、GitHub、微信提醒等
- 把一个人的经验打包成团队可以复用的 skill

## 你可以怎么跟我说话

不用写技术需求，也不用说专业术语。可以直接说人话：

- “每天帮我检查一下有没有打下班卡。”
- “把这个流程整理成别人能看懂的文档。”
- “把这个工具做成 skill，方便同事下载。”
- “帮我看一下为什么这个命令跑不通。”
- “帮我发到 GitHub。”

我会先判断要做什么，然后一步步执行。如果需要登录、授权、发消息、推送代码，我会先说明风险和需要你确认的地方。

## 当前已经做好的技能：钉钉考勤微信提醒

这是一个已经打包好的 Codex skill，适合同事复制使用。

它能做什么：

- 每天固定时间检查你的钉钉考勤
- 判断有没有有效的下班打卡
- 要求下班打卡时间必须在 18:00 之后
- 如果没打，或者打卡时间早于 18:00，就通过微信提醒你

它不会做什么：

- 不会替你打卡
- 不会读取别人的考勤
- 不会共享你的钉钉登录信息
- 不会把你的 Server 酱 SendKey 放到 GitHub

## 使用前需要准备什么

每个人都要准备自己的账号和密钥。

### 1. 公司管理员开启钉钉 CLI

管理员需要在钉钉开发者平台打开：

```text
更多 -> 基本信息 -> CLI 访问管理
```

需要确认：

- CLI 管理已开启
- 使用范围包含你本人
- 允许成员通过 CLI 访问个人数据

### 2. 你本人登录钉钉 CLI

每个人都要在自己的电脑上登录自己的钉钉账号：

```bash
dws auth login --device --force
```

登录后确认查到的是自己：

```bash
dws contact user get-self --format json
```

### 3. 配置微信提醒

微信提醒使用 Server 酱：

```text
https://sct.ftqq.com/
```

扫码登录后复制自己的 SendKey，并保存到本机：

```bash
mkdir -p "$HOME/.codex/secrets"
chmod 700 "$HOME/.codex/secrets"
printf "%s\n" "你的SendKey" > "$HOME/.codex/secrets/serverchan_sendkey.txt"
chmod 600 "$HOME/.codex/secrets/serverchan_sendkey.txt"
```

## 去哪里下载这个 skill

GitHub 地址：

```text
https://github.com/ruoyushi/company_work
```

skill 路径：

```text
skills/dingtalk-attendance-wechat-reminder
```

安装方式：

```bash
mkdir -p "$HOME/.codex/skills"
cp -R skills/dingtalk-attendance-wechat-reminder "$HOME/.codex/skills/"
```

安装后重启 Codex。

## 给同事的一句话版本

如果你也经常忘记下班打卡，可以安装这个 skill。它会每天检查你的钉钉下班卡，如果 18:00 之后没有有效下班打卡，就发微信提醒你。

每个人查的都是自己的钉钉账号，微信提醒也发到自己的微信。

## 注意事项

- 不要把自己的 SendKey 发给别人
- 不要把密钥提交到 GitHub
- 不要用别人的钉钉账号登录
- 第一次查询考勤时，钉钉可能会要求你授权 `attendance.record:get`
- 如果换了公司或钉钉主组织，需要重新登录

## 后续还能扩展什么

这只是第一个技能。后续还可以继续做：

- 每日待办提醒
- 会议前资料准备
- 周报草稿生成
- 钉钉文档自动整理
- GitHub 项目发布助手
- 公司内部常用流程问答

如果你有一个每天都要重复做的流程，大概率也可以把它变成一个 skill。
