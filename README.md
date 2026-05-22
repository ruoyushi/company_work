# 钉钉考勤微信提醒 Skill

这是一个给 Codex 使用的 skill：每天检查当前登录用户自己的钉钉考勤，如果没有在规定时间之后完成有效下班打卡，就通过 Server 酱发送微信提醒。

## 适合谁

- 使用钉钉打卡
- 希望每天自动检查下班卡
- 希望通过微信收到提醒
- 愿意让自己的钉钉账号在本机登录 DingTalk Workspace CLI

## 重要提醒

每个人都必须使用自己的：

- 钉钉账号
- DingTalk Workspace CLI 登录状态
- Server 酱 SendKey

不要把任何人的 SendKey、token 或本机登录凭证提交到 GitHub。

## 安装方式

把这个仓库里的 skill 文件夹复制到你的 Codex skills 目录：

```bash
mkdir -p "$HOME/.codex/skills"
cp -R skills/dingtalk-attendance-wechat-reminder "$HOME/.codex/skills/"
```

然后重启 Codex。

## Skill 路径

```text
skills/dingtalk-attendance-wechat-reminder/
```

主要文件：

- `SKILL.md`：中文傻瓜版配置说明
- `scripts/check_attendance_and_remind.py`：检查考勤并发送微信提醒的脚本
- `agents/openai.yaml`：Codex UI 元信息

## 快速测试

进入 skill 目录：

```bash
cd "$HOME/.codex/skills/dingtalk-attendance-wechat-reminder"
python3 scripts/check_attendance_and_remind.py --dry-run
```

`--dry-run` 只检查，不发送微信。

完整配置请看：

```text
skills/dingtalk-attendance-wechat-reminder/SKILL.md
```
