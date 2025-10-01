#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库模块
用于将对话数据保存到 SQLite 数据库
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class KimiDatabase:
    """Kimi 数据库管理类"""
    
    def __init__(self, db_path: str = 'kimi_data.db'):
        """
        初始化数据库
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = Path(db_path)
        self.conn = None
        self.cursor = None
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        # 创建对话表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt TEXT NOT NULL,
                packets_count INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建数据包表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS packets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                url TEXT,
                method TEXT,
                timestamp TEXT,
                request_headers TEXT,
                response_headers TEXT,
                response_body TEXT,
                status_code INTEGER,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id)
            )
        ''')
        
        # 创建索引
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_conversation_timestamp 
            ON conversations(timestamp)
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_packet_conversation 
            ON packets(conversation_id)
        ''')
        
        self.conn.commit()
    
    def save_conversation(self, prompt: str, packets: List[Dict]) -> int:
        """
        保存对话数据
        
        Args:
            prompt: 提示词
            packets: 数据包列表
            
        Returns:
            对话 ID
        """
        timestamp = datetime.now().isoformat()
        
        # 插入对话记录
        self.cursor.execute('''
            INSERT INTO conversations (timestamp, prompt, packets_count)
            VALUES (?, ?, ?)
        ''', (timestamp, prompt, len(packets)))
        
        conversation_id = self.cursor.lastrowid
        
        # 插入数据包记录
        for packet in packets:
            self.cursor.execute('''
                INSERT INTO packets (
                    conversation_id, url, method, timestamp,
                    request_headers, response_headers, response_body, status_code
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                conversation_id,
                packet.get('url'),
                packet.get('method'),
                packet.get('timestamp'),
                json.dumps(packet.get('request_headers', {})),
                json.dumps(packet.get('response_headers', {})),
                str(packet.get('response_body')),
                packet.get('status_code')
            ))
        
        self.conn.commit()
        return conversation_id
    
    def get_conversation(self, conversation_id: int) -> Optional[Dict]:
        """
        获取对话数据
        
        Args:
            conversation_id: 对话 ID
            
        Returns:
            对话数据字典
        """
        # 获取对话信息
        self.cursor.execute('''
            SELECT id, timestamp, prompt, packets_count, created_at
            FROM conversations
            WHERE id = ?
        ''', (conversation_id,))
        
        row = self.cursor.fetchone()
        if not row:
            return None
        
        conversation = {
            'id': row[0],
            'timestamp': row[1],
            'prompt': row[2],
            'packets_count': row[3],
            'created_at': row[4]
        }
        
        # 获取数据包
        self.cursor.execute('''
            SELECT url, method, timestamp, request_headers, 
                   response_headers, response_body, status_code
            FROM packets
            WHERE conversation_id = ?
            ORDER BY id
        ''', (conversation_id,))
        
        packets = []
        for row in self.cursor.fetchall():
            packet = {
                'url': row[0],
                'method': row[1],
                'timestamp': row[2],
                'request_headers': json.loads(row[3]) if row[3] else {},
                'response_headers': json.loads(row[4]) if row[4] else {},
                'response_body': row[5],
                'status_code': row[6]
            }
            packets.append(packet)
        
        conversation['packets'] = packets
        return conversation
    
    def get_all_conversations(self, limit: int = 100) -> List[Dict]:
        """
        获取所有对话列表
        
        Args:
            limit: 返回数量限制
            
        Returns:
            对话列表
        """
        self.cursor.execute('''
            SELECT id, timestamp, prompt, packets_count, created_at
            FROM conversations
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))
        
        conversations = []
        for row in self.cursor.fetchall():
            conversations.append({
                'id': row[0],
                'timestamp': row[1],
                'prompt': row[2],
                'packets_count': row[3],
                'created_at': row[4]
            })
        
        return conversations
    
    def search_conversations(self, keyword: str) -> List[Dict]:
        """
        搜索对话
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            匹配的对话列表
        """
        self.cursor.execute('''
            SELECT id, timestamp, prompt, packets_count, created_at
            FROM conversations
            WHERE prompt LIKE ?
            ORDER BY created_at DESC
        ''', (f'%{keyword}%',))
        
        conversations = []
        for row in self.cursor.fetchall():
            conversations.append({
                'id': row[0],
                'timestamp': row[1],
                'prompt': row[2],
                'packets_count': row[3],
                'created_at': row[4]
            })
        
        return conversations
    
    def get_statistics(self) -> Dict:
        """
        获取统计信息
        
        Returns:
            统计数据字典
        """
        # 总对话数
        self.cursor.execute('SELECT COUNT(*) FROM conversations')
        total_conversations = self.cursor.fetchone()[0]
        
        # 总数据包数
        self.cursor.execute('SELECT COUNT(*) FROM packets')
        total_packets = self.cursor.fetchone()[0]
        
        # 最近对话时间
        self.cursor.execute('''
            SELECT created_at FROM conversations 
            ORDER BY created_at DESC LIMIT 1
        ''')
        row = self.cursor.fetchone()
        last_conversation = row[0] if row else None
        
        return {
            'total_conversations': total_conversations,
            'total_packets': total_packets,
            'last_conversation': last_conversation
        }
    
    def export_to_json(self, output_dir: str = 'exported_data'):
        """
        导出所有数据到 JSON 文件
        
        Args:
            output_dir: 输出目录
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        conversations = self.get_all_conversations(limit=999999)
        
        for conv in conversations:
            full_conv = self.get_conversation(conv['id'])
            filename = output_path / f"conversation_{conv['id']}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(full_conv, f, ensure_ascii=False, indent=2)
        
        print(f"已导出 {len(conversations)} 个对话到 {output_dir}")
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()


# 使用示例
if __name__ == '__main__':
    # 创建数据库实例
    with KimiDatabase() as db:
        # 示例：保存对话
        test_packets = [
            {
                'url': 'https://www.kimi.com/api/chat',
                'method': 'POST',
                'timestamp': datetime.now().isoformat(),
                'request_headers': {'Content-Type': 'application/json'},
                'response_headers': {'Content-Type': 'text/event-stream'},
                'response_body': 'data: {"text": "Hello"}',
                'status_code': 200
            }
        ]
        
        conv_id = db.save_conversation("测试 prompt", test_packets)
        print(f"保存对话，ID: {conv_id}")
        
        # 获取对话
        conversation = db.get_conversation(conv_id)
        print(f"获取对话: {conversation['prompt']}")
        
        # 获取统计
        stats = db.get_statistics()
        print(f"统计信息: {stats}")

