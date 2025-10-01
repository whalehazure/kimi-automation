import json
import sys
from pathlib import Path

"""
解析 kimi 保存的 response_body 流。
该流是多条帧直接拼接：
 4字节长度(二进制) + 1字节flags(可见为一些非 ASCII -> 在 JSON 序列化中显示成 \uFFFD 或 � ) + JSON文本帧
在保存为 JSON 时，非文本部分被转义为 \u0000 等。
我们这里利用原字符串中的 \u0000 来定位长度字段被破坏的位置，直接用启发式：
 以 \u0000\u0000\u0000 开头的一段 -> 跳过4个\u0000 + 可能的单字节 flag，然后读取直到下一个 \u0000\u0000\u0000\u0000(长度字段) 之前的 JSON。
这一做法是“近似”解析，遇到嵌套 \u0000 有误报风险。更精确应基于原始二进制。
"""

def heuristic_split(stream: str):
    parts = []
    i = 0
    n = len(stream)
    sentinel = '\u0000\u0000\u0000\u0000'
    while True:
        idx = stream.find(sentinel, i)
        if idx == -1:
            # 剩余尾部尝试解析
            tail = stream[i:].strip()
            if tail:
                parts.append(tail)
            break
        # 之前的payload
        if idx > i:
            chunk = stream[i:idx]
            if chunk:
                parts.append(chunk)
        # 跳过 sentinel
        i = idx + len(sentinel)
    return parts


def clean_frame(frame: str):
    # 去掉可能开头的 flag 字节显示成的替换符 '�' 或其它不可见控制
    frame = frame.lstrip('\ufffd\uFFFD�')
    return frame.strip()


def try_parse_json(frame: str):
    frame = clean_frame(frame)
    try:
        return json.loads(frame), None
    except Exception as e:
        return None, str(e)


def parse_response_body(body: str):
    frames = heuristic_split(body)
    parsed = []
    errors = []
    for raw in frames:
        data, err = try_parse_json(raw)
        if data is not None:
            parsed.append(data)
        else:
            errors.append({'raw_excerpt': raw[:120], 'error': err})
    return parsed, errors


def main(path: str, out: str = None):
    p = Path(path)
    data = json.loads(p.read_text(encoding='utf-8'))
    body = data['packets'][0]['response_body']
    parsed, errors = parse_response_body(body)
    out_path = Path(out) if out else p.with_name(p.stem + '_parsed_frames.json')
    result = {
        'frame_count': len(parsed),
        'frames': parsed,
        'errors': errors,
    }
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('解析完成 ->', out_path, '有效帧:', len(parsed), '解析失败:', len(errors))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python parse_connect_stream.py conversation_xxx.json [输出文件]')
        sys.exit(1)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
