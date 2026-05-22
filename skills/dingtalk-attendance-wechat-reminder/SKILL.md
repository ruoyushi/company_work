---
name: dingtalk-attendance-wechat-reminder
description: 配置和运行一个可复用的钉钉考勤检查器：使用 DingTalk Workspace CLI 读取当前登录用户本人的钉钉考勤，并通过 Server 酱 Turbo 发送微信提醒。适用于 Codex 需要配置每天下班打卡提醒、验证钉钉 CLI 登录、测试个人考勤授权、构建“下班卡缺失或早于指定时间就提醒”的自动任务，或帮助非技术用户安装和排查这套流程。
---

# 钉钉考勤微信提醒

这个 skill 用来实现一个很朴素的规则：

每天下班后，检查我的钉钉考勤。如果没有在规定时间之后完成有效的下班打卡，就给我发一条微信提醒。

重要：每个人都必须登录自己的钉钉账号，并使用自己的 Server 酱 SendKey。不要复用别人的钉钉 token、userId 或 SendKey。

## 白话版准备工作

你可以把这件事理解成三把钥匙：

1. 公司开关：公司管理员要允许成员使用 DingTalk Workspace CLI。
2. 个人登录：你的电脑要用 `dws auth login --device` 登录你自己的钉钉账号。
3. 微信推送：Server 酱给你一个 SendKey，脚本用它给你的微信发提醒。

三把钥匙少一把，提醒都跑不起来。

## 安装钉钉 CLI

先安装 DingTalk Workspace CLI，也就是 `dws`。优先使用钉钉官方仓库里的 release 或安装脚本：

```text
https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli
```

安装后验证：

```bash
dws version
```

如果系统找不到 `dws`，可以把 `DWS_BIN` 设置成完整路径：

```bash
export DWS_BIN="/full/path/to/dws"
```

## 公司管理员要开启什么

请钉钉组织管理员进入：

```text
钉钉开发者平台 -> 更多 -> 基本信息 -> CLI 访问管理
```
<img width="2878" height="1852" alt="image" src="https://github.com/user-attachments/assets/9a2dc1d9-73eb-4e77-b673-2cf2a687d03c" />

管理员需要确认：

- `CLI 管理` 总开关已开启
- `使用范围管理` 选择了“全员可用”，或者“指定人员范围可用”且包含当前用户
- 允许成员通过 CLI 访问个人数据

如果登录时报：

```text
该组织已禁止所有成员使用 CLI
```

说明使用范围还没有对当前用户开放，或者管理员开错了组织。

## 个人登录钉钉

每个使用者都在自己的电脑上运行：

```bash
dws auth login --device --force
```

终端会显示一个链接和验证码。打开链接，输入验证码，然后在钉钉里确认授权。

登录后验证：

```bash
dws auth status
dws contact user get-self --format json
```

一定要确认返回的姓名、组织、手机号是自己本人。不是本人就不要继续配置自动提醒。

## 授权个人考勤权限

第一次查询考勤时，钉钉可能会要求你再授权一次个人考勤权限：

```bash
dws attendance record get --user <你的userId> --date 2026-05-22 --format json
```

如果终端返回一个授权链接，并提示需要 `attendance.record:get`，打开链接授权。用于每日自动提醒时，建议选择永久授权。

## 配置微信提醒

微信提醒使用 Server 酱 Turbo：

```text
https://sct.ftqq.com/
```

用微信扫码登录，复制你的 SendKey。

然后把 SendKey 保存到本机：

```bash
mkdir -p "$HOME/.codex/secrets"
chmod 700 "$HOME/.codex/secrets"
printf "%s\n" "把你的SendKey粘贴到这里" > "$HOME/.codex/secrets/serverchan_sendkey.txt"
chmod 600 "$HOME/.codex/secrets/serverchan_sendkey.txt"
```

不要把这个文件提交到代码仓库。不要把 SendKey 发到公开聊天、公开文档或公开 GitHub 仓库。

## 一条命令测试

进入这个 skill 文件夹后，运行：

```bash
python3 scripts/check_attendance_and_remind.py --dry-run
```

`--dry-run` 的意思是：只检查，不真的发微信。

测试真实微信推送：

```bash
python3 scripts/check_attendance_and_remind.py --send-test
```

检查指定日期：

```bash
python3 scripts/check_attendance_and_remind.py --date 2026-05-22
```

默认的“有效下班卡”规则是：

- 必须有一条下班记录，例如 `下班`、`OffDuty` 或 `退勤`
- 这条记录不能是无效记录，也就是 `invalid` 不能为 `true`
- 打卡时间按北京时间计算，必须在当天 `18:00` 或之后

如果你们公司要求 18:30 之后才算有效，可以改截止时间：

```bash
python3 scripts/check_attendance_and_remind.py --cutoff 18:30
```

## 每日自动任务提示词

如果要让 Codex 创建每天自动运行的任务，建议时间设为每天 18:10，北京时间。任务内容可以写：

```text
运行 dingtalk-attendance-wechat-reminder skill 的钉钉考勤微信提醒脚本。使用当前用户自己的 dws 登录状态。执行：
python3 scripts/check_attendance_and_remind.py --cutoff 18:00
如果脚本返回 missing_or_early_clock_out，就发送或确认已经发送 Server 酱微信提醒。如果 dws 未登录、个人考勤权限缺失、网络不可达或 SendKey 缺失，请明确报告具体阻塞原因，不要假装已经发送提醒。
```

## 常见问题

如果刚登录完，`dws auth status` 仍然显示未登录，可能是当前运行环境访问不了钉钉网络。换到正常网络环境再试。

如果提示 `contact` 或 `attendance` 是 unknown command，先运行：

```bash
dws schema --format json
```

这会让 `dws` 重新发现钉钉可用服务。

如果查询考勤时返回：

```text
PAT_MEDIUM_RISK_NO_PERMISSION
```

说明需要个人授权。打开钉钉返回的授权链接，批准 `attendance.record:get`。

如果微信发送失败，并且报证书错误，脚本会自动回退到系统 `curl`。如果仍然失败，检查网络和 Server 酱 SendKey。

如果换了公司、手机号、主组织，或者怀疑登录账号不对，重新登录：

```bash
dws auth login --device --force
```

## 隐私和安全规则

- 不要写死别人的 userId。
- 不要共享钉钉 token。
- 不要共享 Server 酱 SendKey。
- 开启每日提醒前，先用 `dws contact user get-self --format json` 确认当前登录人。
- 密钥只放在本机 secret 文件或环境变量里。
