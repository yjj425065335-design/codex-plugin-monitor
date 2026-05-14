# Codex plugin Top 10 企业微信推送

这个小项目用于每 30 分钟获取一次 GitHub 上 `codex-plugin` 相关仓库的 Top 10，并推送到企业微信群机器人。

## 使用步骤

1. 在 GitHub 新建一个仓库。
2. 把本项目里的文件上传到仓库。
3. 进入仓库的 `Settings` -> `Secrets and variables` -> `Actions`。
4. 新增一个 Repository secret：
   - Name: `WECHAT_WEBHOOK_URL`
   - Secret: 你的企业微信群机器人 Webhook
5. 进入仓库的 `Actions` 页面，确认 workflow 已启用。

GitHub 会按照 `.github/workflows/codex-plugin-top10.yml` 里的计划，每 30 分钟运行一次。

## 手动测试

在 GitHub 仓库页面进入 `Actions`，选择 `Codex plugin Top 10 to WeCom`，点击 `Run workflow`，可以立刻测试推送效果。
