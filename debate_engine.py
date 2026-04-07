#!/usr/bin/env python3
"""
辩论引擎 - 多Agent辩论系统核心
"""
import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import asyncio


@dataclass
class DebateMessage:
    """辩论消息"""
    agent_name: str
    role: str  # proponent, opponent, judge
    content: str
    timestamp: str
    round_num: int


@dataclass
class AgentProfile:
    """Agent角色配置"""
    name: str
    role: str
    personality: str
    expertise: List[str]
    speaking_style: str


class DebateEngine:
    """辩论引擎"""
    
    def __init__(self, db_path: str = "debates.db"):
        self.db_path = db_path
        self.init_database()
        
        # 默认角色配置
        self.default_agents = {
            "proponent": AgentProfile(
                name="技术乐观派",
                role="proponent",
                personality="理性、数据驱动、前瞻性思维",
                expertise=["技术趋势", "数据分析", "未来预测"],
                speaking_style="逻辑清晰，善用数据支撑观点"
            ),
            "opponent": AgentProfile(
                name="人文关怀派",
                role="opponent",
                personality="批判性思维、关注伦理、重视人性",
                expertise=["伦理道德", "社会影响", "人文关怀"],
                speaking_style="情感共鸣，善用案例和类比"
            ),
            "judge": AgentProfile(
                name="中立评委",
                role="judge",
                personality="客观公正、全面思考、平衡观点",
                expertise=["综合分析", "批判性评估", "总结归纳"],
                speaking_style="客观中立，注重平衡"
            )
        }
    
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 辩论会话表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS debates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                status TEXT DEFAULT 'active',
                winner TEXT,
                summary TEXT
            )
        ''')
        
        # 辩论消息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                debate_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                round_num INTEGER NOT NULL,
                FOREIGN KEY (debate_id) REFERENCES debates(id)
            )
        ''')
        
        # Agent成长记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_growth (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                debate_id INTEGER NOT NULL,
                performance_score REAL,
                strengths TEXT,
                improvements TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (debate_id) REFERENCES debates(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_debate(self, topic: str) -> int:
        """创建新辩论"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO debates (topic, start_time, status)
            VALUES (?, ?, 'active')
        ''', (topic, datetime.now().isoformat()))
        
        debate_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return debate_id
    
    def add_message(self, debate_id: int, agent_name: str, role: str, 
                    content: str, round_num: int):
        """添加辩论消息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages 
            (debate_id, agent_name, role, content, timestamp, round_num)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (debate_id, agent_name, role, content, 
              datetime.now().isoformat(), round_num))
        
        conn.commit()
        conn.close()
    
    def get_debate_messages(self, debate_id: int) -> List[Dict]:
        """获取辩论消息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT agent_name, role, content, timestamp, round_num
            FROM messages
            WHERE debate_id = ?
            ORDER BY timestamp ASC
        ''', (debate_id,))
        
        messages = []
        for row in cursor.fetchall():
            messages.append({
                "agent_name": row[0],
                "role": row[1],
                "content": row[2],
                "timestamp": row[3],
                "round_num": row[4]
            })
        
        conn.close()
        return messages
    
    def end_debate(self, debate_id: int, winner: str = None, summary: str = None):
        """结束辩论"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE debates
            SET end_time = ?, status = 'completed', winner = ?, summary = ?
            WHERE id = ?
        ''', (datetime.now().isoformat(), winner, summary, debate_id))
        
        conn.commit()
        conn.close()
    
    def get_agent_prompt(self, role: str, topic: str, 
                         history: List[Dict] = None) -> str:
        """生成Agent的提示词"""
        agent = self.default_agents.get(role)
        if not agent:
            return ""
        
        prompt = f"""你现在扮演辩论角色：{agent.name}

角色定位：{agent.personality}
专业领域：{', '.join(agent.expertise)}
说话风格：{agent.speaking_style}

辩论主题：{topic}

你的任务：
1. 作为{agent.name}发表观点
2. 保持角色一致性
3. 用专业且有说服力的方式表达
4. 回应对方观点（如有）

请直接发表你的观点，不要解释你在扮演角色。保持简洁有力（100-200字）。
"""
        
        # 添加历史上下文
        if history:
            prompt += "\n\n之前的辩论记录：\n"
            for msg in history[-6:]:  # 最近6条消息
                prompt += f"{msg['agent_name']}: {msg['content']}\n"
        
        return prompt
    
    def export_debate(self, debate_id: int, format: str = "markdown") -> str:
        """导出辩论记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 获取辩论信息
        cursor.execute('''
            SELECT topic, start_time, end_time, winner, summary
            FROM debates
            WHERE id = ?
        ''', (debate_id,))
        
        debate = cursor.fetchone()
        if not debate:
            conn.close()
            return "辩论不存在"
        
        # 获取消息
        messages = self.get_debate_messages(debate_id)
        
        if format == "markdown":
            export = f"""# 辩论记录

## 基本信息
- **主题**: {debate[0]}
- **开始时间**: {debate[1]}
- **结束时间**: {debate[2] or '进行中'}
- **获胜方**: {debate[3] or '待定'}

## 辩论过程

"""
            for msg in messages:
                export += f"### {msg['agent_name']} (第{msg['round_num']}轮)\n"
                export += f"{msg['content']}\n\n"
            
            if debate[4]:
                export += f"## 总结\n{debate[4]}\n"
        
        conn.close()
        return export


# 测试代码
if __name__ == "__main__":
    engine = DebateEngine()
    
    # 创建测试辩论
    debate_id = engine.create_debate("AI是否会取代人类工作")
    print(f"创建辩论 ID: {debate_id}")
    
    # 添加测试消息
    engine.add_message(debate_id, "技术乐观派", "proponent",
                      "我认为AI会取代大量重复性工作", 1)
    engine.add_message(debate_id, "人文关怀派", "opponent",
                      "人类的创造力无法被替代", 1)
    
    # 获取消息
    messages = engine.get_debate_messages(debate_id)
    print(f"消息数量: {len(messages)}")
    
    # 导出
    export = engine.export_debate(debate_id)
    print(export)
