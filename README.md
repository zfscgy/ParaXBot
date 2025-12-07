# 自动推文分析推送助手 （基于 Parallax 本地部署 Qwen3-8B）

通过Playwright自动实时爬取推特的主页推送，然后推送到 Telegram 机器人。包含3种推送模式：

1. 定时推送，固定时间推送前一段时间的推文总结
2. 手动推送，通过向 Bot 发送 `\summary` 自动产生总结
3. 重要消息实时推送。涉及到重要新闻或是其他用户指定的“重要信息”时，Bot 会立即发送消息，让你不错过实时新闻。

## 安装
通过 pip/conda 新建一个 Python 环境
```bash
pip install -r requirements
```

## 使用
此时默认你已经有一个Telegram Bot，若没有，请参考 [Telegram Bot 官方指南](https://core.telegram.org/bots/tutorial)。你只需要获取一个 Bot Token 即可进行接下来的操作。
**启动程序**
1. 启动 Parallax：这部分参见 [Github Parallax](https://github.com/GradientHQ/parallax/blob/main/docs/user_guide/install.md) 的启动方式即可。
   注意， Windows 需要在 WSL 中安装 Parallax。若安装出现错误，主要排查：cuda-toolkits 是否正确安装，各个cuda依赖库的版本是否一致；`LIBRARY_PATH` 和 `LD_LIBRARY_PATH` 可能也需要设置。
2. 设置环境变量：在 `.env`文件中加入 `TELEGRAM_BOT_TOKEN='xxxxx'` 以及 `PARALAX_API_BASE='http://localhost:3001/v1`（视个人情况修改）

3. 启动调试模式的Chrome：需要通过 ` --remote-debugging-port=9222` 启动一个调试模式的 Chrome，并且登陆上你的账号，切换到"Following"页面（这是为了让爬虫可以正常工作）。

4. 启动 Python 脚本：
```bash
python start.py
```

**推文分析规则**：
修改 `rules/important.json` 和 `rules/summary.json`，可以告诉模型如何总结以及判断重要消息。修改后重新启动脚本。