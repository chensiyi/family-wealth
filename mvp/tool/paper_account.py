"""极简虚拟仓工具（技术负责人履职，虚拟盘、无真实资金）。

用法: python paper_account.py buy sh510500 1000
     python paper_account.py sell sh510500 500
仅用标准库；行情取自腾讯公开接口，账本持久化到 paper.json。
"""
import json, os, datetime, sys, urllib.request

DB = "mvp/tool/paper.json"
API = "https://qt.gtimg.cn/q="

def get_price(code):
    """腾讯公开行情接口，返回当前价（接口为 gbk 编码）"""
    try:
        with urllib.request.urlopen(API + code, timeout=5) as r:
            return float(r.read().decode("gbk").split("~")[3])
    except Exception as e:
        raise RuntimeError(f"行情获取失败 {code}: {e}")

def trade(code, qty, act="buy"):
    """建仓/平仓 + 写入交易记录（持久化到 paper.json）"""
    db = json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else {"pos": {}, "log": []}
    px = get_price(code)
    delta = qty if act == "buy" else -qty
    db["pos"][code] = round(db["pos"].get(code, 0) + delta, 4)
    if db["pos"][code] == 0:
        db["pos"].pop(code, None)
    db["log"].append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "code": code, "action": act, "qty": qty,
        "price": px, "hold": db["pos"].get(code, 0)
    })
    json.dump(db, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return px

if __name__ == "__main__":
    act, code, qty = sys.argv[1], sys.argv[2], float(sys.argv[3])
    print(f"{act} {code} {qty} @ {trade(code, qty, act)}")
