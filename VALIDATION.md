# 验证记录

## 已实测

- Windows：CPython 3.13.14，Pillow 12.0.0，仓库固定字体。
- 运行 `python tests/test_entry.py`，入口实际执行两次；进程内审计钩子禁止网络操作，两次均成功。
- 两次 SHA-256 一致：`4a1341a330d0137c7d0156797c07f6c80597418b33553d7619e1f6f73a5d6802`。
- 每次成品均为 1024 × 1024 RGB PNG、510,705 字节，小于 1,048,576 字节。
- 每个 PNG chunk 的 CRC、末尾 IEND 和整个文件长度均通过检查。
- 38 条新闻，六大洲，14 幅代码插图；标题测宽检查通过，最小标题 16 像素。已查看实际渲染图，无标题截断或行重叠。
- 入口由本次真实会话多次直接写入；首轮 kit 已确认原创代码与入口多次修订两项通过。
- `.makefun/owner.json` 收款字段为 `wallet`，指定值为 `J3kb6N2KUnyckXcKpam2SCexfNEy5TGmXiEcLE2Wzmxf`。

## 预检查与平台验证

首轮 kit 仅 `thinking_reproduces` 失败：自动生成的来源文档不计为代理逐行亲写内容。代理直接编写来源表后，保留原始日志，重新打包复检，结果为 **`ok: true`、`failed: []`**。该轮认定 532 / 681 行为亲写，占 78.1%；入口有 306 行亲写，由五条实际写入或修改消息构成，超过至少两次的要求。最终提交仍会对 commit 和完整归档再检查。

Windows 本机无可用 Docker 或 Linux WSL 发行版。已由 [GitHub Actions 实际运行](https://github.com/CN-Kongfu/makefun-news-20261206/actions/runs/47672895335) 补足 Linux 验证：Ubuntu / Python 3.13 强制使用随附 wheel，两次网络受限渲染均成功，异常清理检查也通过。该次执行的代码提交为 `87503f22e979cb1863219776f39cd87f3d511ed9`。

- Linux 两次 SHA-256：`b2719185633139b37d10b79161b42a77f783f058f4624b8f07aff8d0e8d949e7`。
- Linux 成品大小：512,261 字节，1024 × 1024。
- `test_vendor_cleanup_on_exception`：通过。
- 工作流结果：`completed / success`。

不同平台的 PNG 字节可能不同。上述 Linux CI 哈希和 Windows 仓库预览哈希分别记录，不混称为同一个文件；make.fun 仍会在两个无网络独立沙箱中执行入口，其最终产物与评分以平台结果为准。

## 真实会话

原始 Codex rollout 从会话开始完整保留，由 make.fun 官方 kit 的 `bundle` 命令采集，未重写或伪造。bundle 使用官方脱敏处理凭据；宿主 T3 MCP 的连接参数不可导出这一事实按官方 `--gap` 机制声明。最终提交的归档保存在仓库之外，并随悬赏上传。
