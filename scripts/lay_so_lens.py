#!/usr/bin/env python3
"""Ghép số liệu cho MARKET LENS (cuối ngày) -> du_lieu_lens.json cho scripts/weha_lens.py.

Chạy: python3 scripts/lay_so_lens.py --ngay 2026-12-17 --nhap nhap.json --out du_lieu_lens.json

Script TỰ LẤY (REST công khai của Vietcap, qua curl):
  - thanh khoản khớp lệnh HOSE, bảng dòng tiền theo ngành (13 nhóm ICB cấp 1, giá trị, % giá, tỷ lệ tăng/đứng/giảm)
  - khối ngoại HOSE: mua/bán/ròng phiên, ròng 5 phiên, top 5 mua/bán ròng
  - lịch sử thanh khoản data/lich_su_thanh_khoan.json (đọc 9 phiên trước, ghi thêm phiên hôm nay)

Agent phải đưa vào file nhap.json (lấy từ MCP, script không gọi được MCP):
  {
   "indices": {"VNINDEX": {"close": 1648.63, "ref": 1657.60}, "VN30": {...}, "HNXINDEX": {...}, "HNXUPCOMINDEX": {...}},
   "thoa_thuan": 5428.6,                       # tỷ đồng, HOSE, cuối phiên (Vietcap get_exchange_put_through, ses.st=final, d=ngày phiên)
   "tu_doanh": {"rows": [["11/12", -771.4], ...5 phiên, phiên cuối là hôm nay...],     # tỷ đồng, HOSE (Vietcap get_top_proprietary, exchanges=["HOSE"])
                "buy": [["GEX", 305.4], ...5], "sell": [["MWG", -201.6], ...5]}       # top 5 mua/bán ròng của phiên hôm nay
  }
Thiếu mục nào thì mục đó bị bỏ khỏi ảnh (không bịa số). Mã thoát: 0 ổn, 3 sai ngày/chưa kết phiên, 4 thiếu số bắt buộc.
"""
import argparse, json, os, subprocess, sys, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://trading.vietcap.com.vn/api"
HDR = ["-H", "content-type: application/json", "-H", "origin: https://trading.vietcap.com.vn",
       "-H", "referer: https://trading.vietcap.com.vn/iq/market", "-A", "Mozilla/5.0"]
VN_DOW = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
NHOM = {"8300": "Ngân hàng", "8600": "Bất động sản", "8700": "Dịch vụ tài chính",
        "3300": "Hàng Tiêu dùng", "3500": "Hàng Tiêu dùng", "3700": "Hàng Tiêu dùng",
        "2300": "Công nghiệp", "2700": "Công nghiệp", "1300": "Nguyên vật liệu", "1700": "Nguyên vật liệu",
        "5300": "Dịch vụ Tiêu dùng", "5500": "Dịch vụ Tiêu dùng", "5700": "Dịch vụ Tiêu dùng",
        "7500": "Tiện ích Cộng đồng", "0500": "Dầu khí", "9500": "Công nghệ Thông tin",
        "4500": "Dược phẩm và Y tế", "8500": "Bảo hiểm"}


def thoat(code, msg):
    print(("LỖI " if code else "") + msg, file=sys.stderr); sys.exit(code)


def curl(path, body=None):
    cmd = ["curl", "-s", "--compressed", "-m", "40", *HDR]
    if body is not None:
        cmd += ["-X", "POST", "-d", json.dumps(body)]
    out = subprocess.run(cmd + [API + path], capture_output=True).stdout
    try:
        j = json.loads(out)
    except Exception:
        thoat(4, f"{path}: phản hồi không phải JSON")
    if isinstance(j, dict) and j.get("error"):
        thoat(4, f"{path}: {j.get('message')}")
    return j


def ddmm(d):
    return f"{d.day:02d}/{d.month:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ngay", required=True, help="ngày phiên YYYY-MM-DD")
    ap.add_argument("--nhap", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--thu", action="store_true", help="chạy thử: chỉ cảnh báo khi sai ngày/chưa kết phiên (KHÔNG dùng khi chạy thật)")
    ap.add_argument("--lich-su", default=os.path.join(ROOT, "data", "lich_su_thanh_khoan.json"))
    a = ap.parse_args()
    ngay = dt.date.fromisoformat(a.ngay)
    nhap = json.load(open(a.nhap, encoding="utf-8"))
    bo = []  # các mục bị bỏ vì thiếu số

    # ---- bảng giá HOSE (khớp lệnh, dòng tiền ngành) ----
    sym = curl("/price/symbols/getAll")
    hose = {x["symbol"]: x["icbCode2"] for x in sym if x["type"] == "STOCK" and x["board"] == "HSX"}
    pl = curl("/price/symbols/getList", {"symbols": list(hose)})
    ngay_bg = defaultdict(int)
    for x in pl:
        ngay_bg[(x["listingInfo"].get("tradingDate") or "")] += 1
    ngay_bang = max(ngay_bg, key=ngay_bg.get)
    ended = sum(1 for x in pl if x["matchPrice"].get("session") == "ENDED")
    if (ngay_bang != a.ngay or ended < len(pl) * 0.8) and a.thu:
        print(f"CẢNH BÁO (chạy thử): bảng giá ở phiên {ngay_bang}, {ended}/{len(pl)} mã kết phiên", file=sys.stderr)
    elif ngay_bang != a.ngay or ended < len(pl) * 0.8:
        thoat(3, f"bảng giá đang ở phiên {ngay_bang}, {ended}/{len(pl)} mã đã kết phiên; cần phiên {a.ngay} đã kết thúc")
    khop = sum(x["matchPrice"]["accumulatedValue"] for x in pl) / 1000.0
    sec = defaultdict(lambda: [0.0, 0.0, 0.0, 0, 0, 0, 0])
    for x in pl:
        m, li = x["matchPrice"], x["listingInfo"]
        g = NHOM.get(hose[li["symbol"]])
        if not g:
            continue
        r = sec[g]
        ref = m.get("referencePrice") or li.get("refPrice"); px = m.get("matchPrice") or ref
        r[0] += m["accumulatedValue"] / 1000.0
        if ref and px:
            sh = li.get("listedShare") or 0
            r[1] += px * sh; r[2] += ref * sh
            r[3 if px > ref else (5 if px < ref else 4)] += 1
        r[6] += 1
    sector_rows = []
    for k, r in sorted(sec.items(), key=lambda t: -t[1][0]):
        n = r[6]
        sector_rows.append([k, round((r[1] / r[2] - 1) * 100, 2) if r[2] else 0.0, round(r[0], 1),
                            round(r[3] / n * 100, 1), round(r[4] / n * 100, 1), round(r[5] / n * 100, 1)])
    sector_rows = sector_rows[:5]

    # ---- khối ngoại ----
    t0 = int(dt.datetime(ngay.year, ngay.month, ngay.day, tzinfo=dt.timezone(dt.timedelta(hours=7))).timestamp())
    day = curl("/market-watch/v4/ForeignVolumeChart/getAll", {"group": "HOSE", "timeFrame": "ONE_DAY", "from": t0 - 20 * 86400, "to": t0 + 86399})
    mn = curl("/market-watch/v4/ForeignVolumeChart/getAll", {"group": "HOSE", "timeFrame": "ONE_MINUTE", "from": t0, "to": t0 + 86399})
    buy = sum(float(x["foreignBuyValue"]) for x in mn) / 1e9
    sell = sum(float(x["foreignSellValue"]) for x in mn) / 1e9
    if not mn or buy + sell == 0:
        thoat(4, "không có số khối ngoại phiên hôm nay")
    truoc = []
    for x in day:
        d = dt.datetime.fromtimestamp(int(x["truncTime"]), dt.timezone.utc).date()
        if d < ngay:
            truoc.append((d, (float(x["foreignBuyValue"]) - float(x["foreignSellValue"])) / 1e9))
    truoc.sort()
    f5 = [[ddmm(d), round(v, 1)] for d, v in truoc[-4:]] + [[ddmm(ngay), round(buy - sell, 1)]]
    top = curl("/market-watch/v4/ForeignNetValue/top", {"group": "HOSE", "timeFrame": "ONE_DAY", "from": t0, "to": t0 + 86399})
    ft = {"buy": [[x["symbol"], round(float(x["net"]) / 1e9, 1)] for x in top["netBuy"][:5]],
          "sell": [[x["symbol"], round(float(x["net"]) / 1e9, 1)] for x in top["netSell"][:5]]}
    if len(ft["buy"]) < 5 or len(ft["sell"]) < 5:
        thoat(4, "thiếu top mua/bán ròng khối ngoại")

    # ---- thanh khoản: lịch sử + hôm nay ----
    tt = nhap.get("thoa_thuan")
    if tt is None:
        thoat(4, "nhap.json thiếu thoa_thuan (thỏa thuận HOSE hôm nay)")
    ls = json.load(open(a.lich_su, encoding="utf-8")) if os.path.exists(a.lich_su) else []
    ls = [x for x in ls if x["d"] != a.ngay] + [{"d": a.ngay, "khop": round(khop, 1), "tt": round(float(tt), 1)}]
    ls.sort(key=lambda x: x["d"])
    liq = [[ddmm(dt.date.fromisoformat(x["d"])), x["khop"], x["tt"]] for x in ls[-10:]]
    if len(liq) < 10:
        print(f"CẢNH BÁO: lịch sử thanh khoản mới có {len(liq)} phiên", file=sys.stderr)
    os.makedirs(os.path.dirname(a.lich_su), exist_ok=True)
    json.dump(ls[-60:], open(a.lich_su, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    # ---- chỉ số ----
    ten = [("VNINDEX", "VN-Index"), ("VN30", "VN30"), ("HNXINDEX", "HNX-Index"), ("HNXUPCOMINDEX", "UPCoM")]
    ix = nhap.get("indices", {})
    if "VNINDEX" not in ix:
        thoat(4, "nhap.json thiếu VNINDEX")
    indices = [[t, ix[k]["close"], ix[k]["ref"]] for k, t in ten if k in ix]

    d = {"mode": "cuoi", "file_date": ngay.strftime("%d-%m-%Y"),
         "date_label": f"{VN_DOW[ngay.weekday()]}, {ngay.day:02d}/{ngay.month:02d}/{ngay.year}",
         "session_label": ddmm(ngay), "indices": indices,
         "foreign_net": round(buy - sell, 1), "foreign_buy": round(buy), "foreign_sell": round(sell),
         "foreign10": f5, "foreign_top": ft, "liq10": liq, "sector": {"rows": sector_rows}}
    td = nhap.get("tu_doanh")
    if td and td.get("rows") and td.get("buy") and td.get("sell"):
        d["prop5"] = td["rows"][-5:]; d["prop_top"] = {"buy": td["buy"][:5], "sell": td["sell"][:5]}
    else:
        bo.append("tự doanh")
    json.dump(d, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"OK {a.ngay}: khớp {khop:.0f} tỷ, thỏa thuận {tt} tỷ, khối ngoại ròng {buy - sell:.1f} tỷ; mục bị bỏ: {bo or 'không'}")


if __name__ == "__main__":
    main()
