#!/usr/bin/env python3
"""
Agent角色扮演 - 使用OpenClaw的subagent功能实现辩论Agent
"""
import json
import asyncio
from typing import Dict, List, Optional
from debate_engine import DebateEngine


class DebateAgent:
    """辩论Agent - 基于OpenClaw subagent"""
    
    def __init__(self, role: str, profile):
        self.role = role
        self.profile = profile
        # 兼容Dict和AgentProfile对象
        self.name = profile.name if hasattr(profile, 'name') else profile['name']
        self.engine = DebateEngine()
    
    async def generate_response(self, topic: str, 
                                history: List[Dict] = None,
                                round_num: int = 1) -> str:
        """
        生成Agent的辩论响应
        
        这里会调用OpenClaw的sessions_spawn创建子Agent
        """
        # 生成提示词
        prompt = self.engine.get_agent_prompt(
            self.role, topic, history
        )
        
        # 添加轮次信息
        prompt += f"\n\n当前是第{round_num}轮辩论。"
        
        # 这里应该调用OpenClaw的subagent功能
        # 目前先用模拟响应
        response = await self._mock_response(topic, round_num)
        
        return response
    
    async def _mock_response(self, topic: str, round_num: int) -> str:
        """模拟响应（用于测试）"""
        mock_responses = {
            "proponent": {
                1: f"关于'{topic}'，我持支持态度。从技术发展的历史来看，每一次技术革命都会带来生产力的巨大提升。",
                2: "我理解对方的担忧，但历史告诉我们，技术进步总是利大于弊。关键在于如何适应和引导。",
                3: "综上所述，我认为技术进步是不可逆转的趋势，我们应该积极拥抱而不是恐惧。"
            },
            "opponent": {
                1: f"关于'{topic}'，我持谨慎态度。我们不能只看技术带来的便利，更要考虑其潜在的社会影响。",
                2: "对方提到了历史，但每一次技术革命也带来了新的挑战和不平等。我们需要更全面的思考。",
                3: "总之，技术发展需要与人文关怀相平衡，盲目乐观是不可取的。"
            },
            "judge": {
                1: "双方观点都很有价值。正方强调了技术进步的必然性，反方提醒我们要关注社会影响。",
                2: "辩论进入第二轮，双方都有加强论据。正方提供了数据支撑，反方提出了伦理考量。",
                3: "综合评价：正方逻辑清晰，数据充分；反方人文关怀深刻，论证有力。这是一场高质量的辩论。"
            }
        }
        
        return mock_responses.get(self.role, {}).get(round_num, "我暂时没有更多观点。")


class DebateOrchestrator:
    """辩论编排器 - 协调多个Agent进行辩论"""
    
    def __init__(self):
        self.engine = DebateEngine()
        self.agents = {}
    
    def setup_agents(self):
        """设置辩论Agent"""
        profiles = self.engine.default_agents
        
        self.agents = {
            role: DebateAgent(role, profile)
            for role, profile in profiles.items()
        }
    
    async def run_debate(self, topic: str, rounds: int = 3) -> Dict:
        """
        执行完整辩论
        
        返回：辩论结果
        """
        # 创建辩论
        debate_id = self.engine.create_debate(topic)
        
        # 设置Agent
        self.setup_agents()
        
        # 执行多轮辩论
        for round_num in range(1, rounds + 1):
            # 获取历史消息
            history = self.engine.get_debate_messages(debate_id)
            
            # 正方发言
            proponent_msg = await self.agents['proponent'].generate_response(
                topic, history, round_num
            )
            self.engine.add_message(
                debate_id, 
                self.agents['proponent'].name,
                'proponent',
                proponent_msg,
                round_num
            )
            
            # 反方发言
            opponent_msg = await self.agents['opponent'].generate_response(
                topic, history, round_num
            )
            self.engine.add_message(
                debate_id,
                self.agents['opponent'].name,
                'opponent',
                opponent_msg,
                round_num
            )
            
            # 评委点评（最后一轮）
            if round_num == rounds:
                judge_msg = await self.agents['judge'].generate_response(
                    topic, history, round_num
                )
                self.engine.add_message(
                    debate_id,
                    self.agents['judge'].name,
                    'judge',
                    judge_msg,
                    round_num
                )
        
        # 结束辩论
        self.engine.end_debate(
            debate_id,
            winner="双方各有优势",
            summary="这是一场高质量的辩论，双方都展现了专业素养。"
        )
        
        # 返回辩论结果
        return {
            "debate_id": debate_id,
            "topic": topic,
            "rounds": rounds,
            "status": "completed",
            "messages": self.engine.get_debate_messages(debate_id)
        }
    
    async def get_debate_summary(self, debate_id: int) -> str:
        """获取辩论摘要"""
        return self.engine.export_debate(debate_id)


# 集成到OpenClaw的接口
async def start_debate_in_feishu(chat_id: str, topic: str) -> Dict:
    """
    在飞书群聊中开始辩论
    
    这是OpenClaw调用的主入口
    """
    orchestrator = DebateOrchestrator()
    
    # 执行辩论
    result = await orchestrator.run_debate(topic)
    
    # 格式化为飞书消息
    messages = []
    for msg in result['messages']:
        role_emoji = {
            'proponent': '🤖',
            'opponent': '🤖',
            'judge': '⚖️'
        }
        emoji = role_emoji.get(msg['role'], '💬')
        messages.append(f"{emoji} **{msg['agent_name']}** (第{msg['round_num']}轮):\n{msg['content']}")
    
    return {
        "chat_id": chat_id,
        "debate_id": result['debate_id'],
        "topic": topic,
        "formatted_messages": "\n\n---\n\n".join(messages),
        "raw_result": result
    }


# 测试代码
if __name__ == "__main__":
    async def test():
        # 测试完整辩论流程
        orchestrator = DebateOrchestrator()
        result = await orchestrator.run_debate(
            "AI是否会取代人类工作",
            rounds=3
        )
        
        print(f"辩论ID: {result['debate_id']}")
        print(f"主题: {result['topic']}")
        print(f"状态: {result['status']}")
        print(f"消息数: {len(result['messages'])}")
        
        # 测试导出
        summary = await orchestrator.get_debate_summary(result['debate_id'])
        print("\n" + "="*50)
        print(summary)
    
    asyncio.run(test())
