from textwrap import dedent

class Texts:
    introduction = dedent("""
        Hello {username}! 👋
        欢迎使用基于 Parallax 开发的推文分析机器人！
        该机器人会自动向您推送近期的推文的总结。
        当有重要推文出现时，机器人也会第一时间通知您。
        你可以使用的命令如下：
        /help - 显示帮助命令
        /summary - 立刻总结最近的推文
    """)