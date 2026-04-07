#!/usr/bin/env python3
"""
飞书集成 - 处理飞书消息的辩论命令
"""
import sys
sys.path.insert(0, '/root/.openclaw/workspace-opengl/skills/debate')

from feishu_handler import FeishuDebateHandler

def handle_feishu_message(text: str, chat_id: str) -> str:
    """处理飞书消息并返回响应"""
    handler = FeishuDebateHandler()
    command_type, params = handler.parse_command(text)
    
    # 注意: FeishuDebateHandler使用异步方法
    import asyncio
    
    if command_type == 'start':
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(handler.handle_start_debate(chat_id, params))
        loop.close()
        return result
    elif command_type == 'history':
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(handler.handle_history(chat_id))
        loop.close()
        return result
    elif command_type == 'export':
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(handler.handle_export(chat_id, params))
        loop.close()
        return result
    else:
        return None

if __name__ == '__main__':
    # 测试
    print(handle_feishu_message("@OpenClaw 开始辩论 AI是否会取代人类", "test_chat_123"))
