import json
import shlex
import subprocess
import sys
from urllib.request import Request, urlopen


def request(method, params, number=None):
    data = {"jsonrpc": "2.0", "method": method, "params": params}
    if number is not None:
        data["id"] = number

    cmd = ["curl", "-sS", "-i", "--max-time", "15", "http://127.0.0.1:8000/mcp",
           "-H", "Content-Type: application/json",
           "-H", "Accept: application/json, text/event-stream"]
    if method != "initialize":
        cmd += ["-H", "MCP-Protocol-Version: 2025-11-25"]
    cmd += ["--data", json.dumps(data, ensure_ascii=False)]
    print(shlex.join(cmd))
    raw = subprocess.check_output(cmd, text=True)
    print(raw)
    headers, body = raw.split("\n\n", 1)
    if number is None:
        assert headers.split()[1] == "202" and not body.strip()
        return
    response = json.loads(body)
    assert headers.split()[1] == "200" and response["id"] == number
    result = response["result"]
    assert not result.get("isError")
    return result


def call(name, args, number):
    res = request("tools/call", {"name": name, "arguments": args}, number)
    return res["content"][0]["text"]


def chat(messages, tools):
    data = {"model": "qwen3:4b", "messages": messages, "stream": False,
            "think": False, "options": {"temperature": 0, "num_ctx": 4096}}
    if tools:
        data["tools"] = tools
    req = Request("http://127.0.0.1:11435/api/chat", data=json.dumps(data).encode(),
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=300) as response:
        return json.load(response)["message"]


def ask(tools):
    functions = []
    for t in tools:
        info = {"name": t["name"], "description": t["description"],
                "parameters": t["inputSchema"]}
        functions.append({"type": "function", "function": info})

    question = "Где встречается клуб с идентификатором orbit?"
    print(question)
    messages = [
        {"role": "system", "content": "Узнай ответ через подходящий инструмент. Сохрани регистр идентификатора. Затем ответь по-русски кратко, укажи точный номер аудитории."},
        {"role": "user", "content": question}
    ]
    reply = chat(messages, functions)
    messages.append(reply)
    calls = reply["tool_calls"]
    assert len(calls) == 1
    print(json.dumps(calls[0], ensure_ascii=False))
    fn = calls[0]["function"]
    assert fn["name"] in [t["name"] for t in tools]
    result = call(fn["name"], fn["arguments"], 3)
    messages.append({"role": "tool", "tool_name": fn["name"], "content": result})
    answer = chat(messages, [])["content"].rsplit("</think>", 1)[-1].strip()
    assert answer and "<think>" not in answer and result in answer
    print("Ответ:", answer)


def main():
    mode = sys.argv[1]
    init = request("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                    "clientInfo": {"name": "club-client", "version": "1.0"}}, 1)
    assert init["protocolVersion"] == "2025-11-25"
    request("notifications/initialized", {})
    tools = request("tools/list", {}, 2)["tools"]
    names = [t["name"] for t in tools]
    if mode == "ping":
        assert names == ["ping"] and not tools[0]["inputSchema"].get("required")
        result = call("ping", {}, 3)
        assert result == "pong"
    elif mode == "lookup":
        assert "ping" in names and "lookup_club_room" in names
        room = call("lookup_club_room", {"club_id": "orbit"}, 3)
        missing = call("lookup_club_room", {"club_id": "ORBIT"}, 4)
        assert room == "Б-204" and missing == "Клуб не найден"
    elif mode == "chat":
        ask(tools)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
