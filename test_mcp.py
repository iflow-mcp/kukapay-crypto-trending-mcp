#!/usr/bin/env python3
import asyncio
import json
import sys
import subprocess

async def test_mcp():
    # 启动MCP服务器
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "main.py",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "test", "version": "1.0"}
        }
    }

    print(f"Sending: {json.dumps(init_request)}")
    proc.stdin.write((json.dumps(init_request) + "\n").encode())
    await proc.stdin.drain()

    # 读取响应
    try:
        response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=5)
        print(f"Received: {response_line.decode().strip()}")
        response = json.loads(response_line.decode().strip())
        print(f"Parsed: {response}")

        # 发送initialized通知
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }

        print(f"Sending: {json.dumps(initialized_notification)}")
        proc.stdin.write((json.dumps(initialized_notification) + "\n").encode())
        await proc.stdin.drain()

        # 发送tools/list请求
        list_tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }

        print(f"Sending: {json.dumps(list_tools_request)}")
        proc.stdin.write((json.dumps(list_tools_request) + "\n").encode())
        await proc.stdin.drain()

        # 读取响应
        response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=30)
        print(f"Received: {response_line.decode().strip()}")
        response = json.loads(response_line.decode().strip())
        print(f"Parsed: {response}")

        if "result" in response and "tools" in response["result"]:
            tools = response["result"]["tools"]
            print(f"✅ Found {len(tools)} tools")
            for tool in tools:
                print(f"  - {tool.get('name')}: {tool.get('description')}")

    except asyncio.TimeoutError:
        print("❌ Timeout")
    finally:
        proc.terminate()
        await proc.wait()

if __name__ == "__main__":
    asyncio.run(test_mcp())