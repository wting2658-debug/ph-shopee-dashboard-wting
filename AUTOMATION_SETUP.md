# 自动刷新配置

## 已实现

- GitHub Actions 每天 `03:00 UTC` 运行，即北京时间 `11:00`。
- Actions 下载三个 Google Sheet CSV，重新生成 `index.html` 并推送到 `main`。
- Cloudflare Pages 的 `/refresh-data` Function 可由看板“立即更新”按钮触发同一工作流。

## 启用线上“立即更新”

1. 在 GitHub 创建 Fine-grained personal access token。
2. Resource owner 选择 `wting2658-debug`。
3. Repository access 只选择 `ph-shopee-dashboard-wting`。
4. Repository permissions 将 `Actions` 设置为 `Read and write`。
5. 在 Cloudflare Pages 项目打开 `Settings` → `Variables and Secrets`。
6. 为 Production 添加加密变量 `GITHUB_ACTIONS_TOKEN`，值为上一步的 Token。
7. 再添加加密变量 `REFRESH_KEY`，值为自定义刷新口令。
8. 重新部署当前项目。

Token 仅保存在 Cloudflare 服务端，不会进入浏览器或 HTML。
点击看板“立即更新”时输入 `REFRESH_KEY`；同一浏览器会话只需输入一次。

如果 GitHub Actions 的提交步骤提示无写入权限，请进入仓库 `Settings` → `Actions` → `General`，将 `Workflow permissions` 设置为 `Read and write permissions`。

## 手动备用入口

也可以进入 GitHub 仓库的 `Actions` → `Refresh dashboard data` → `Run workflow` 手动运行。

## 刷新异常处理

补贴日表和月表的未来占位行如果包含 `#N/A`、`#REF!` 等公式错误，对应指标保留为 `null`，并记录到 `subsidy_data.json` 的 `audit.future_formula_errors` 和构建日志。不会将缺数当成 0，也不影响已有日期的累计与同期比较。当前及历史日期的异常、未知数字格式和重复记录仍会终止构建，避免发布错误金额。

刷新失败时，接口返回具体失败步骤及对应 Actions 运行链接；即使步骤查询暂时失败，也保留原刷新失败状态。只有数据构建和对应的 Cloudflare 发布都成功，才返回刷新完成。

### 新品未来上新日期冲突

同一 Product ID 的多个上新日期均晚于北京时间今天时，仅暂缓该链接的新品统计，其他有效链接继续刷新。不自动挑选日期。冲突日期及源表行号写入 `mappingIssues`、Actions warning 和新品专区的统计口径说明；源表日期统一后下次刷新自动恢复。涉及今天或历史日期的冲突仍中止处理，防止错误重算历史指标。
