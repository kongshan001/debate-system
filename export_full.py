#!/usr/bin/env python3
import sqlite3
from datetime import datetime

conn = sqlite3.connect('debates.db')
cursor = conn.cursor()

# 导出所有辩论
cursor.execute('''
SELECT d.id, d.topic, d.status, d.winner, d.start_time,
m.agent_name, m.role, m.content, m.timestamp, m.round_num
from debates d
left join messages m on d.id = m.debate_id
order by d.id, m.round_num
''')

debates = {}
for row in cursor.fetchall():
    debate_id = row[0]
    if debate_id not in debates:
        debates[debate_id] = {
            'id': debate_id,
            'topic': row[1],
            'status': row[2],
            'winner': row[3],
            'start_time': row[4],
            'messages': []
        }
    if row[5]:  # 如果有消息
        debates[debate_id]['messages'].append({
            'agent_name': row[5],
            'role': row[6],
            'content': row[7],
            'timestamp': row[8],
            'round_num': row[9]
        })

# 生成Markdown
output = []
for debate_id in sorted(debates.keys()):
    d = debates[debate_id]
    output.append(f"\n# 🎭 辩论 #{d['id']}: {d['topic']}\n")
    output.append(f"\n**状态**: {d['status']}\n")
    output.append(f"**获胜方**: {d['winner'] or '未定'}\n")
    output.append(f"**时间**: {d['start_time']}\n")
    
    if d['messages']:
        output.append(f"\n## 消息记录\n")
        for msg in sorted(d['messages'], key=lambda x: (x['round_num'] or 0, x['timestamp'] or '')):
            output.append(f"\n### 第{msg['round_num']}轮 - {msg['role']}\n")
            output.append(f"**{msg['agent_name']}**:\n{msg['content']}\n")

# 保存到文件
with open('debate_export_full.md', 'w', encoding='utf-8') as f:
    f.write('# 🎭 辩论系统完整导出\n\n')
    f.write(f'导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
    f.write(f'总辩论数: {len(debates)}场\n\n')
    f.write('---\n\n')
    f.write('\n'.join(output))

print(f'✅ 导出完成！共 {len(debates)} 场辩论')
print(f'文件: debate_export_full.md')
