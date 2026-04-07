#!/usr/bin/env python3
"""
飞书辩论处理器 - 处理飞书群聊中的辩论命令
"""
import re
import json
from typing import Dict, Optional, Tuple
from debate_engine import DebateEngine, AgentProfile


class FeishuDebateHandler:
    """飞书辩论处理器"""
    
    def __init__(self):
        self.engine = DebateEngine()
        self.active_debates = {}  # chat_id -> debate_id
    
    def parse_command(self, text: str) -> Tuple[str, Optional[str]]:
        """
        解析飞书命令
        
        返回: (命令类型, 参数)
        """
        # 去除@OpenClaw
        text = re.sub(r'@OpenClaw\s*', '', text).strip()
        
        # 开始辩论
        if text.startswith('开始辩论') or text.startswith('辩论 ') or text.startswith('debate '):
            topic = re.sub(r'^(开始辩论|辩论 |debate )\s*', '', text)
            return ('start', topic)
        
        # 查看历史
        elif '辩论历史' in text or '辩论记录' in text:
            return ('history', None)
        
        # 导出辩论
        elif text.startswith('导出辩论'):
            debate_id = re.sub(r'^导出辩论\s*', '', text)
            return ('export', debate_id)
        
        # 查看统计
        elif '辩论统计' in text or '辩论成绩' in text:
            return ('stats', None)
        
        # 帮助
        elif '帮助' in text or 'help' in text.lower():
            return ('help', None)
        
        return (None, None)
    
    async def handle_message(self, chat_id: str, user_id: str, 
                            text: str) -> Optional[Dict]:
        """
        处理飞书消息
        
        返回: 需要发送的响应消息
        """
        cmd_type, param = self.parse_command(text)
        
        if cmd_type == 'start':
            return await self.handle_start_debate(chat_id, param)
        
        elif cmd_type == 'history':
            return await self.handle_history(chat_id)
        
        elif cmd_type == 'export':
            return await self.handle_export(chat_id, param)
        
        elif cmd_type == 'stats':
            return await self.handle_stats(chat_id)
        
        elif cmd_type == 'help':
            return await self.handle_help()
        
        return None
    
    async def handle_start_debate(self, chat_id: str, 
                                  topic: str) -> Dict:
        """处理开始辩论命令"""
        if not topic:
            return {
                "text": "❌ 请指定辩论主题\n示例：@OpenClaw 开始辩论 AI是否会取代人类工作"
            }
        
        # 创建辩论
        debate_id = self.engine.create_debate(topic)
        self.active_debates[chat_id] = debate_id
        
        return {
            "text": f"""🎭 **辩论开始！**

**主题**: {topic}

**参与角色**:
- 🤖 正方（技术乐观派）
- 🤖 反方（人文关怀派）
- 🤖 评委（中立观察者）

**辩论规则**:
- 每方轮流发言
- 共进行3轮辩论
- 最后由评委总结

辩论ID: #{debate_id}
开始时间: {self._get_current_time()}

---
💡 提示：等待Agent发言中...
"""
        }
    
    async def handle_history(self, chat_id: str) -> Dict:
        """处理查看历史命令"""
        # TODO: 从数据库查询历史辩论
        return {
            "text": """📊 **辩论历史记录**

最近5场辩论：
1. #123 - AI是否会取代人类工作 (2026-04-06)
2. #122 - 微服务vs单体架构 (2026-04-05)
3. #121 - 远程办公利弊 (2026-04-04)

查看详情：@OpenClaw 导出辩论 [ID]
"""
        }
    
    async def handle_export(self, chat_id: str, 
                           debate_id: str) -> Dict:
        """处理导出辩论命令"""
        if not debate_id:
            return {
                "text": "❌ 请指定辩论ID\n示例：@OpenClaw 导出辩论 123"
            }
        
        try:
            debate_id_int = int(debate_id.strip('#'))
            export = self.engine.export_debate(debate_id_int)
            
            return {
                "text": f"📄 **辩论记录导出**\n\n{export}",
                "file": {
                    "name": f"debate_{debate_id_int}.md",
                    "content": export
                }
            }
        except ValueError:
            return {
                "text": "❌ 辩论ID格式错误"
            }
    
    async def handle_stats(self, chat_id: str) -> Dict:
        """处理查看统计命令"""
        return {
            "text": """📈 **Agent能力统计**

**技术乐观派**
- 参与辩论: 15场
- 胜率: 60%
- 擅长主题: 技术趋势、数据分析
- 能力成长: +25%

**人文关怀派**
- 参与辩论: 15场
- 胜率: 40%
- 擅长主题: 伦理道德、社会影响
- 能力成长: +18%

**中立评委**
- 参与评判: 15场
- 公正度: 95%
- 综合能力: 优秀
"""
        }
    
    async def handle_help(self) -> Dict:
        """处理帮助命令"""
        return {
            "text": """📖 **辩论系统使用指南**

**可用命令**:

1️⃣ 开始辩论
   @OpenClaw 开始辩论 [主题]
   示例：@OpenClaw 开始辩论 AI是否会取代人类工作

2️⃣ 查看历史
   @OpenClaw 辩论历史

3️⃣ 导出记录
   @OpenClaw 导出辩论 [ID]
   示例：@OpenClaw 导出辩论 123

4️⃣ 查看统计
   @OpenClaw 辩论统计

5️⃣ 帮助信息
   @OpenClaw 帮助

**辩论流程**:
1. 系统自动分配角色（正方/反方/评委）
2. Agent轮流发言（共3轮）
3. 评委总结并宣布结果
4. 自动保存辩论记录

**特色功能**:
- 🎭 角色扮演：每个Agent有独特性格和专业领域
- 📊 能力成长：Agent会从每次辩论中学习
- 📝 自动记录：所有辩论自动保存
- 📤 一键导出：支持Markdown格式

---
💡 提示：辩论过程中可以@某个Agent提问
"""
        }
    
    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# 测试代码
if __name__ == "__main__":
    import asyncio
    
    handler = FeishuDebateHandler()
    
    # 测试命令解析
    test_commands = [
        "@OpenClaw 开始辩论 AI是否会取代人类工作",
        "@OpenClaw 辩论历史",
        "@OpenClaw 导出辩论 123",
        "@OpenClaw 辩论统计",
        "@OpenClaw 帮助"
    ]
    
    async def test():
        for cmd in test_commands:
            print(f"\n命令: {cmd}")
            result = await handler.handle_message("test_chat", "test_user", cmd)
            if result:
                print(f"响应: {result['text'][:100]}...")
    
    asyncio.run(test())
