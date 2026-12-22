#!/usr/bin/env python3
"""Bản tin "Phiên sáng" của Weha: tự lấy số lúc 11:30, dựng ảnh 1080x1920 (xuất nét gấp đôi) và tin nhắn.

Chạy hằng ngày (chỉ trong giờ nghỉ trưa 11:30-13:00):
    python3 scripts/weha_phien_sang.py --png bantin/2026-12-23-trua.png --txt bantin/2026-12-23-trua.txt --luu /tmp/so.json
Dựng lại từ số đã lưu (không gọi mạng):
    python3 scripts/weha_phien_sang.py --tu scripts/vi_du_phien_sang.json --png /tmp/a.png --txt /tmp/a.txt
--thu : bỏ kiểm tra giờ, CHỈ để thử giao diện, không dùng để đăng.

Mã thoát: 0 ổn | 3 không có phiên hôm nay hoặc sai giờ | 4 thiếu số bắt buộc hoặc số không khớp | 5 ảnh bị tràn.
Câu chữ và màu tự đổi theo phiên tăng hay giảm. Thiếu khối ngoại/phái sinh/thanh khoản thì bỏ phần đó và in CẢNH BÁO.
"""
import argparse, collections, datetime as dt, json, math, os, re, subprocess, sys

API = "https://trading.vietcap.com.vn/api"
HDR = ["-H", "content-type: application/json", "-H", "origin: https://trading.vietcap.com.vn",
       "-H", "referer: https://trading.vietcap.com.vn/iq/market", "-A", "Mozilla/5.0"]
VN = dt.timezone(dt.timedelta(hours=7))
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
NGANH = {"0500": "Dầu khí", "1300": "Hóa chất", "1700": "Tài nguyên", "2300": "Xây dựng", "2700": "Công nghiệp",
         "3300": "Ô tô, phụ tùng", "3500": "Thực phẩm", "3700": "Hàng gia dụng", "4500": "Y tế", "5300": "Bán lẻ",
         "5500": "Truyền thông", "5700": "Du lịch", "6500": "Viễn thông", "7500": "Tiện ích", "8300": "Ngân hàng",
         "8500": "Bảo hiểm", "8600": "Bất động sản", "8700": "Chứng khoán", "9500": "Công nghệ"}
SO_MA, MA_TOI_THIEU = 50, 5
MUC, DO, LA, XAM, XANH, VANG = "#15161a", "#D0342C", "#0B8457", "#6a6d75", "#0b2559", "#f1d852"


def thoat(ma, loi):
    print("LỖI: " + loi, file=sys.stderr)
    sys.exit(ma)


def canh_bao(s):
    print("CẢNH BÁO: " + s)


# ------------------------------------------------------------------ lấy số
def goi(path, body=None, bat_buoc=True):
    cmd = ["curl", "-sS", "--compressed", "-m", "40", "--retry", "2", *HDR]
    if body is not None:
        cmd += ["-X", "POST", "-d", json.dumps(body)]
    r = subprocess.run(cmd + [API + path], capture_output=True)
    try:
        j = json.loads(r.stdout)
        if isinstance(j, dict) and j.get("error"):
            raise ValueError(j.get("message"))
        return j
    except Exception as e:
        loi = f"{path}: {r.stderr.decode()[:200] or e}"
        if bat_buoc:
            thoat(4, loi)
        canh_bao(loi)
        return None


def nen(tf, n, den):
    z = goi("/chart/OHLCChart/gap-chart", {"timeFrame": tf, "symbols": ["VNINDEX"], "to": den, "countBack": n})[0]
    return [dict(t=dt.datetime.fromtimestamp(int(t), VN), h=h, l=l, c=c, gt=a) for t, h, l, c, a in
            zip(z["t"], z["h"], z["l"], z["c"], z["accumulatedValue"])]


def lay_so(thu):
    now = dt.datetime.now(VN)
    if not thu and not dt.time(11, 30) <= now.time() < dt.time(13, 0):
        thoat(3, f"chỉ chạy trong 11:30-13:00, bây giờ là {now:%H:%M}")
    ts, d0 = int(now.timestamp()), now.date()
    trua = dt.time(11, 30)
    ph = [b for b in nen("ONE_MINUTE", 300, ts) if b["t"].date() == d0 and b["t"].time() <= trua]
    if len(ph) < 30:
        thoat(3, f"không có phiên giao dịch sáng {d0:%d/%m/%Y}")
    ix = {x["symbol"]: x for x in goi("/price/marketIndex/getList", {"symbols": ["VNINDEX", "VN30"]})}
    vni = ix["VNINDEX"]
    ref, gia = vni["refPrice"], round(vni["price"], 2)
    if not thu and abs(gia - ph[-1]["c"]) > 3:
        thoat(4, f"điểm VN-Index không khớp: bảng giá {gia}, nến cuối {ph[-1]['c']}")
    duong = {}
    for b in ph:                                   # đóng cửa mỗi 5 phút
        m = b["t"].hour * 60 + b["t"].minute + 1
        duong[min(690, math.ceil(m / 5) * 5)] = b["c"]
    duong[690] = gia
    d = dict(ngay=d0.isoformat(), ref=ref, diem=gia, cao=max(max(b["h"] for b in ph), gia),
             thap=min(min(b["l"] for b in ph), gia), duong=sorted(duong.items()))

    # cổ phiếu HOSE
    loai = {x["symbol"]: (x["type"], x["icbCode2"]) for x in goi("/price/symbols/getAll")}
    ds = [x["symbol"] for x in goi("/price/symbols/getByGroup?group=HOSE")]
    cp, gt, kl = [], 0, 0
    for x in goi("/price/symbols/getList", {"symbols": ds}):
        l, m = x["listingInfo"], x["matchPrice"]
        gt += m.get("accumulatedValue") or 0
        kl += m.get("accumulatedVolume") or 0
        if loai.get(l["symbol"], ("",))[0] != "STOCK" or not l.get("refPrice") or not l.get("listedShare"):
            continue
        p, r = m.get("matchPrice") or 0, l["refPrice"]
        cp.append((l["symbol"], loai[l["symbol"]][1], (p or r) * l["listedShare"] / 1e9, (p / r - 1) * 100 if p else 0, bool(p)))
    if len(cp) < 300 or gt <= 0:
        thoat(4, f"bảng giá HOSE thiếu mã ({len(cp)})")
    cp.sort(key=lambda z: -z[2])
    d.update(khop_gt=gt / 1e3, khop_kl=kl / 1e6, tang=sum(z[4] and z[3] > 0 for z in cp), giam=sum(z[4] and z[3] < 0 for z in cp),
             ma=[[z[0], round(z[3], 4)] for z in cp[:SO_MA]])
    nh = collections.defaultdict(list)
    for z in cp:
        if z[1] in NGANH:
            nh[NGANH[z[1]]].append(z)
    d["nganh"] = [[n, sum(z[2] * z[3] for z in v) / sum(z[2] for z in v), len(v)] for n, v in nh.items() if len(v) >= MA_TOI_THIEU]
    d["nganh_ghi"] = "HOSE"

    im = goi("/market-watch/v2/IndexImpactChart/getData", {"group": "HOSE", "timeFrame": "ONE_DAY"})
    d["keo"] = sorted(([x["symbol"], x["impact"]] for x in im["topUp"] if x["impact"] > 0), key=lambda z: -z[1])[:5]
    d["de"] = sorted(([x["symbol"], x["impact"]] for x in im["topDown"] if x["impact"] < 0), key=lambda z: z[1])[:5]

    t0 = int(dt.datetime(d0.year, d0.month, d0.day, tzinfo=dt.timezone.utc).timestamp())
    f = goi("/market-watch/v4/ForeignVolumeChart/getAll", {"from": t0, "to": ts, "group": "HOSE", "timeFrame": "ONE_MINUTE"}, False)
    top = goi("/market-watch/v4/ForeignNetValue/top", {"from": t0, "to": ts, "group": "HOSE", "timeFrame": "ONE_DAY"}, False)
    if f and top and top.get("netBuy") and top.get("netSell"):
        v = lambda x, k: float(x[k] or 0)
        d["ngoai"] = sum(v(x, "foreignBuyValue") - v(x, "foreignSellValue") for x in f) / 1e9
        d["ngoai_mua"] = sorted(([x["symbol"], v(x, "net") / 1e9] for x in top["netBuy"]), key=lambda z: -z[1])[:5]
        d["ngoai_ban"] = sorted(([x["symbol"], v(x, "net") / 1e9] for x in top["netSell"]), key=lambda z: z[1])[:5]

    hd = goi("/price/symbols/getByGroup?group=FU_INDEX", None, False)
    if hd:
        ps = goi("/price/symbols/getList", {"symbols": [x["symbol"] for x in hd]}, False) or []
        ps = [x for x in ps if x["listingInfo"].get("mappingSymbol") == "VN30F1M" and x["matchPrice"].get("matchPrice")]
        if ps:
            l, p = ps[0]["listingInfo"], ps[0]["matchPrice"]["matchPrice"]
            d["ps"] = dict(ten="VN30F " + l["lastTradingDate"][3:], gia=p, pct=(p / l["refPrice"] - 1) * 100, basis=p - ix["VN30"]["price"])

    # thanh khoản gồm thỏa thuận, lũy kế đến 11:30 của từng phiên
    luy = {}
    for b in nen("ONE_HOUR", 170, ts):
        if b["t"].hour <= 11:
            luy[b["t"].date()] = b["gt"] / 1e3
    nay = luy.pop(d0, 0)
    truoc = [luy[k] for k in sorted(luy, reverse=True)][:20]
    if nay > 0 and len(truoc) == 20 and nay >= d["khop_gt"] * (0 if thu else .99):
        d["tk"] = [["Sáng nay", nay], ["Sáng qua", truoc[0]]] + [[n, sum(truoc[:k]) / k] for n, k in
                                                                (("TB 1 tuần", 5), ("TB 2 tuần", 10), ("TB 1 tháng", 20))]
    else:
        canh_bao(f"bỏ mục thanh khoản (sáng nay {nay:.0f}, có {len(truoc)} phiên trước)")
    return d


# ------------------------------------------------------------------ định dạng và câu chữ
def so(x, n=2):
    return f"{abs(x):,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def dau(x, n=1):
    return ("" if round(x, n) == 0 else "+" if x > 0 else "−") + so(x, n)


def mau(x, n=1):
    return "" if round(x, n) == 0 else "g" if x > 0 else "r"


def cau_chu(d):
    chg = d["chg"] = round(d["diem"] - d["ref"], 2)
    d["pct"] = chg / d["ref"] * 100
    ngang, len_ = abs(d["pct"]) < .05, chg > 0
    b = lambda s: f"<b>{s}</b>"
    chinh, nguoc = (d["keo"], d["de"]) if len_ else (d["de"], d["keo"])
    c = {}
    c["nhan"] = "VN-Index đi ngang" if ngang else "VN-Index tăng" if len_ else "VN-Index mất"
    c["dong2"] = f"điểm, {'ở mức' if ngang else 'lên' if len_ else 'lùi về'} {so(d['diem'])}"
    y = ""
    if not ngang:
        y = f"Chỉ số {'tăng' if len_ else 'giảm'} <b class=\"{'g' if len_ else 'r'}\">{so(d['pct'])}%</b>. "
    if not ngang and len(chinh) >= 2:
        s = abs(chinh[0][1] + chinh[1][1])
        tl = s / abs(chg)
        muc = "tăng" if len_ else "giảm"
        phan = f"nhiều hơn cả mức {muc}" if tl > 1 else f"hơn một nửa mức {muc}" if tl > .5 else f"khoảng {tl * 100:.0f}% mức {muc}"
        y += f"Riêng {b(chinh[0][0])} và {b(chinh[1][0])} {'góp' if len_ else 'lấy đi'} {b(so(s, 1) + ' điểm')}, {phan}. "
        if len(nguoc) >= 2:
            y += f"{b(nguoc[0][0])} và {b(nguoc[1][0])} {'ghìm' if len_ else 'đỡ'} điểm."
    elif len(d["keo"]) >= 2 and len(d["de"]) >= 2:
        y += (f"{b(d['keo'][0][0])} và {b(d['keo'][1][0])} kéo lên nhiều nhất, "
              f"{b(d['de'][0][0])} và {b(d['de'][1][0])} đè xuống nhiều nhất.")
    c["y"] = y.strip()

    gia = [v for _, v in d["duong"]]
    bien = max(d["cao"] - d["thap"], .01)
    vi_tri = (d["diem"] - d["thap"]) / bien
    tren, duoi = any(v > d["ref"] for v in gia[1:-1]), any(v < d["ref"] for v in gia[1:-1])
    if ngang:
        t = "Giằng co quanh tham chiếu cả buổi sáng"
    elif len_:
        t = ("Có lúc đỏ, " if duoi else "Xanh suốt buổi sáng, ") + ("chốt gần mức cao nhất" if vi_tri > .8 else
             "nhưng thu hẹp đà tăng" if vi_tri < .5 else "chốt trên tham chiếu")
    else:
        t = ("Có lúc xanh, " if tren else "Đỏ suốt buổi sáng, ") + ("rồi trượt về gần đáy phiên" if vi_tri < .2 and tren else
             "chốt gần mức thấp nhất" if vi_tri < .2 else "thu hẹp đà giảm cuối phiên" if vi_tri > .5 else "chốt dưới tham chiếu")
    c["bd"] = t

    g, tg = d["giam"], d["tang"]
    lon, nho, ten, ten2, m1, m2 = (g, tg, "giảm", "tăng", "r", "g") if g >= tg else (tg, g, "tăng", "giảm", "g", "r")
    r = lon / max(nho, 1)
    c["rong"] = (f"Số mã {ten}", lon, m1, (f"gấp khoảng {so(r, 0)} lần số mã {ten2}" if r >= 1.75 else f"nhiều hơn số mã {ten2}")
                 + f" (<b class=\"{m2}\">{nho}</b>)")
    if "ngoai" in d:
        mua = d["ngoai"] > 0
        c["ngoai"] = f"tỷ đồng, {'mua' if mua else 'bán'} ròng" + ("" if ngang else
                     f" dù chỉ số {'tăng' if len_ else 'giảm'}" if mua != len_ else f", cùng chiều chỉ số")
    if "tk" in d:
        n0 = d["tk"][0][1]
        ss = [n0 / v - 1 for _, v in d["tk"][1:]]
        c["tk"] = ("Thanh khoản thấp hơn mọi mốc cùng giờ" if max(ss) < 0 else "Thanh khoản cao hơn mọi mốc cùng giờ" if min(ss) > 0
                   else f"Thanh khoản {'cao' if ss[-1] > 0 else 'thấp'} hơn trung bình 1 tháng")
    ng = sorted(d["nganh"], key=lambda z: z[1])
    gi, ta = sum(round(z[1], 1) < 0 for z in ng), sum(round(z[1], 1) > 0 for z in ng)
    if len(ng) > 5:
        ng = ng[:3] + ng[-2:] if gi >= ta else ng[:2] + ng[-3:]
    c["ng_ds"] = ng
    c["ng"] = f"{max(gi, ta)} trên {len(d['nganh'])} nhóm ngành {'giảm' if gi >= ta else 'tăng'} ({d['nganh_ghi']})"
    return c


def dam(s):
    o = ""
    for ch in s:
        n = ord(ch)
        o += chr(0x1D5D4 + n - 65) if "A" <= ch <= "Z" else chr(0x1D5EE + n - 97) if "a" <= ch <= "z" else chr(0x1D7EC + n - 48) if "0" <= ch <= "9" else ch
    return o


def tin_nhan(d, thu_ngay):
    D = lambda x, n=2: dam(dau(x, n))
    S = lambda x, n=0: dam(so(x, n))
    up = d["chg"] > 0
    p = [f"{dam('MARKET LENS')} · Phiên sáng {thu_ngay}"]
    s = (f"{dam('VN-Index')} tại 11:30 đạt {S(d['diem'], 2)} điểm ({D(d['chg'])} điểm, {D(d['pct'])}%), dao động {S(d['thap'], 2)}–{S(d['cao'], 2)} điểm. "
         f"Khớp lệnh {dam('HOSE')} {S(d['khop_gt'])} tỷ đồng, {S(d['khop_kl'], 1)} triệu cổ phiếu.")
    if "tk" in d:
        r = (d["tk"][0][1] / d["tk"][-1][1] - 1) * 100
        s += f" Gồm thỏa thuận đạt {S(d['tk'][0][1])} tỷ đồng, {'cao' if r > 0 else 'thấp'} hơn {S(abs(r), 1)}% so với bình quân 20 phiên cùng giờ."
    p.append(s)
    lk = lambda v: " và ".join(f"{dam(a)} ({D(x)})" for a, x in v[:2])
    p.append(f"Độ rộng {dam('HOSE')}: {S(d['tang'])} mã tăng, {S(d['giam'])} mã giảm. " +
             (f"{lk(d['keo'])} kéo chỉ số lên, {lk(d['de'])} đè xuống." if up else f"{lk(d['de'])} đè chỉ số, {lk(d['keo'])} kéo lên."))
    s = ""
    if "ngoai" in d:
        x, y = (d["ngoai_mua"], d["ngoai_ban"]) if d["ngoai"] > 0 else (d["ngoai_ban"], d["ngoai_mua"])
        a, c = ("mua", "bán") if d["ngoai"] > 0 else ("bán", "mua")
        s = (f"Khối ngoại {a} ròng {S(d['ngoai'], 1)} tỷ đồng, nhiều nhất {dam(x[0][0])} {S(x[0][1], 1)} tỷ, {dam(x[1][0])} {S(x[1][1], 1)} tỷ; "
             f"{c} ròng {dam(y[0][0])} {S(y[0][1], 1)} tỷ.")
    if "ps" in d:
        q = d["ps"]
        s += f" Phái sinh {dam('VN30F')}{q['ten'][5:]}: {S(q['gia'], 1)} ({D(q['pct'])}%), basis {D(q['basis'])}."
    if s:
        p.append(s.strip())
    kq = f"→ VN-Index {'đi ngang' if abs(d['pct']) < .05 else 'tăng' if up else 'giảm'} với {d['giam']} mã giảm và {d['tang']} mã tăng"
    if "tk" in d:
        kq += f"; thanh khoản {'cao' if d['tk'][0][1] > d['tk'][-1][1] else 'thấp'} hơn bình quân 20 phiên cùng giờ"
    if "ngoai" in d:
        kq += f", khối ngoại {'mua' if d['ngoai'] > 0 else 'bán'} ròng"
    return "\n\n".join(p + [kq + "."]) + "\n"


# ------------------------------------------------------------------ vẽ
def t(x, y, s, z=24, w=500, c=MUC, a="start", o=1):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}" opacity="{o}">{s}</text>'


def tron(a, b, u):
    return "#" + "".join(f"{int(int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u):02x}" for i in (1, 3, 5))


def ve_duong(d, c):
    W, H = 530, 346
    m = "#ff7365" if d["chg"] <= 0 else "#3ddc97"
    v = [x for _, x in d["duong"]] + [d["ref"]]
    lo, hi = min(v), max(v)
    P = [(a, b) for a, b in d["duong"] if a >= 555]
    X = lambda q: 28 + (q - 555) / 135 * (W - 56)
    Y = lambda z: 116 + (hi - z) / max(hi - lo, .01) * 164
    pl = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in P)
    yr, yn = Y(d["ref"]), Y(d["diem"])
    s = (f'<defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{m}" stop-opacity=".5"/>'
         f'<stop offset="1" stop-color="{m}" stop-opacity="0"/></linearGradient></defs><rect width="{W}" height="{H}" fill="{XANH}"/>')
    for q in range(570, 691, 30):
        s += f'<line x1="{X(q):.1f}" x2="{X(q):.1f}" y1="92" y2="306" stroke="#fff" opacity=".08"/>'
    s += (f'<polygon points="{X(P[0][0]):.1f},306 {pl} {X(690)},306" fill="url(#g)"/>'
          f'<line x1="28" x2="{W - 28}" y1="{yr:.1f}" y2="{yr:.1f}" stroke="#fff" stroke-width="2" stroke-dasharray="7 7" opacity=".6"/>'
          f'<polyline points="{pl}" fill="none" stroke="{m}" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>'
          f'<circle cx="{X(690):.1f}" cy="{yn:.1f}" r="16" fill="{m}" opacity=".3"/><circle cx="{X(690):.1f}" cy="{yn:.1f}" r="8" fill="#fff"/>')
    s += t(28, 46, c["bd"], 21, 700, "#fff") + t(28, 76, f"Cao nhất {so(d['cao'])} · Thấp nhất {so(d['thap'])}", 20, 500, "#fff", o=.75)

    # nhãn: tìm chỗ không đè lên đường giá, viền nền để luôn đọc được
    def trong(x0, x1, y0, y1):
        k = 0
        for (a, b), (e, f) in zip(P, P[1:]):
            for i in range(9):
                x, y = X(a + (e - a) * i / 8), Y(b + (f - b) * i / 8)
                k += x0 - 4 < x < x1 + 4 and y0 - 5 < y < y1 + 5
        return k
    dat = []

    def nhan(txt, z, w, ung):
        rong = len(txt) * z * .56
        def phat(q):
            x, y, a = q
            x0 = x - rong if a == "end" else x
            de = sum(not (x0 > r[1] or x0 + rong < r[0] or y < r[2] or y - z > r[3]) for r in dat)
            return trong(x0, x0 + rong, y - z, y) + 60 * de + 60 * (y - z < 84 or y > 302)
        x, y, a = min(ung, key=phat)
        x0 = x - rong if a == "end" else x
        dat.append((x0, x0 + rong, y - z, y))
        return t(x, y, txt, z, w, "#fff", a).replace("<text", f'<text paint-order="stroke" stroke="{XANH}" stroke-width="5" stroke-linejoin="round"')
    tt = nhan(so(d["diem"]), 28, 800, [(W - 52, yn + 8, "end"), (W - 52, yn - 16, "end"), (W - 52, yn + 34, "end"), (W - 28, yn + 46, "end"), (W - 28, yn - 24, "end")])
    tt += nhan(f"Tham chiếu {so(d['ref'])}", 20, 600, [(W - 28, yr - 12, "end"), (W - 28, yr + 26, "end"), (28, yr - 12, "start"), (28, yr + 26, "start"), (200, yr - 12, "start"), (200, yr + 26, "start")])
    s += tt
    for z, q, a in (("09:15", 555, "start"), ("10:00", 600, "middle"), ("10:45", 645, "middle"), ("11:30", 690, "end")):
        s += t(X(q), 331, z, 19, 500, "#fff", a, .7)
    return f'<svg viewBox="0 0 {W} {H}">{s}</svg>'


def ve_nhiet(d):
    G, CH = 6, 66
    CW = (992 - 9 * G) / 10
    s = ""
    for j, (n, v) in enumerate(d["ma"]):
        x, y = (j % 10) * (CW + G), (j // 10) * (CH + G)
        f, u = round(v, 1) == 0, min(abs(v) / 5, 1) ** .85
        k = "#E4E2DB" if f else tron("#F0D3CC" if v < 0 else "#D3E7DB", "#A8301D" if v < 0 else "#2C7A4D", u)
        fc = "#fff" if u > .6 else MUC
        s += f'<rect x="{x:.1f}" y="{y}" width="{CW:.1f}" height="{CH}" rx="7" fill="{k}"/>'
        s += t(x + CW / 2, y + 31, n, 28, 800, fc, "middle") + t(x + CW / 2, y + 57, dau(v), 24, 600, fc, "middle")
    h = math.ceil(len(d["ma"]) / 10) * (CH + G) - G
    for x, k, n in ((0, "#A8301D", "Giảm mạnh"), (165, "#E4E2DB", "Đứng giá"), (308, "#2C7A4D", "Tăng mạnh")):
        s += f'<rect x="{x}" y="{h + 15}" width="17" height="17" rx="4" fill="{k}"/>' + t(x + 25, h + 31, n, 21, 600)
    s += t(992, h + 30, f"{len(d['ma'])} mã vốn hóa lớn HOSE, % thay đổi", 21, 600, XAM, "end")
    return f'<svg viewBox="0 0 992 {h + 38}">{s}</svg>'


def ve_tk(d):
    R, s = d["tk"], ""
    mx, n0 = max(v for _, v in R), R[0][1]
    for i, (n, v) in enumerate(R):
        y, w = i * 37, 540 * v / mx
        s += t(0, y + 27, n, 25, 500 if i else 700)
        s += f'<rect x="170" y="{y + 5}" width="{w:.1f}" height="25" rx="4" fill="{"#C6CBD6" if i else XANH}"/>' + t(184 + w, y + 27, so(v, 0), 25, 800)
        if i:
            p = (n0 / v - 1) * 100
            s += t(992, y + 27, dau(p) + "%", 25, 700, DO if p < 0 else LA, "end")
        else:
            s += t(992, y + 27, "Chênh lệch", 21, 500, XAM, "end")
    return f'<svg viewBox="0 0 992 182">{s}</svg>'


def ve_cap(am, duong, n):
    W, H, s = 474, 36, ""
    mx = max([abs(v) for _, v in am + duong] or [1])
    for ds, x0, k in ((am, 0, DO), (duong, W / 2 + 6, LA)):
        for i, (m, v) in enumerate(ds[:5]):
            y, w = i * H, max(abs(v) * 72 / mx, 3)
            s += t(x0, y + 26, m, 25, 800) + f'<rect x="{x0 + 76}" y="{y + 4}" width="{w:.1f}" height="27" rx="3" fill="{k}"/>'
            s += t(x0 + 85 + w, y + 26, dau(v, 0 if abs(v) >= 1000 else n), 23, 600, k)
    return f'<svg viewBox="0 0 {W} {5 * H}">{s}</svg>'


CSS = """*{box-sizing:border-box;margin:0;padding:0}html{background:#dcdcd8}body{font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#15161a}
#p{width:1080px;height:1920px;margin:0 auto;background:#fff;padding:28px 44px 22px;display:flex;flex-direction:column;justify-content:space-between}
.hd{display:flex;align-items:center;gap:26px}.pill{flex:1;height:76px;border-radius:38px;background:#0b2559;color:#f1d852;display:flex;align-items:center;justify-content:space-between;padding:0 34px 0 22px;font-size:23px;font-weight:600}
.pill b{font-size:50px;font-weight:800;letter-spacing:-2.4px;display:flex;align-items:center;gap:12px}.pill b:before{content:"";width:42px;height:42px;border-radius:50%;background:#f1d852}.hd img{height:56px}
.k{font-size:23px;font-weight:600;line-height:1.25;letter-spacing:-.3px;display:flex;gap:9px;white-space:nowrap}.k:before{content:"";flex:none;width:15px;height:15px;border-radius:50%;background:#15161a;margin-top:7px}
.a{display:grid;grid-template-columns:minmax(0,1fr) 530px;gap:22px}.a>div:first-child{border-left:2px solid #15161a;padding-left:18px;display:flex;flex-direction:column;justify-content:space-between}
.n{letter-spacing:-.055em;line-height:.92;font-weight:800;white-space:nowrap}.th{font-weight:300}
.b{display:grid}.b>div{border-left:2px solid #15161a;padding:0 10px 0 16px;min-width:0}.b .n{font-size:74px;margin:9px 0 7px}
.s{font-size:23px;line-height:1.3;letter-spacing:-.2px}.d{display:grid;grid-template-columns:1fr 1fr;gap:44px}svg{display:block;width:100%;height:auto;font-family:inherit}
.c{display:grid;grid-template-columns:243px 1fr;font-size:22px;font-weight:600;margin:0 0 2px}.r{color:#D0342C}.g{color:#0B8457}
.h{font-size:29px;font-weight:700;letter-spacing:-.6px;margin-bottom:10px;line-height:1.2}.nt{font-size:20px;color:#6a6d75;margin-top:4px;letter-spacing:-.2px}
.sec{display:grid;grid-template-columns:repeat(5,1fr)}.sec>div{border-left:2px solid #15161a;padding-left:14px}.sec span{display:block;font-size:23px;font-weight:500;white-space:nowrap}.sec b{font-size:38px;letter-spacing:-1.5px;line-height:1.1}
.f{display:flex;justify-content:space-between;align-items:center;border-top:2px solid #15161a;padding-top:12px;font-size:19px;color:#6a6d75}.f b{color:#15161a;font-size:22px}"""


def trang(d, c, thu_ngay):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from weha_sang import LOGO
    lon = so(d["chg"])
    co = min(136, int(136 * 5 / len(lon)))
    o = [f'<div><div class="k">Khớp lệnh</div><div class="n"{" style=font-size:62px" if d["khop_gt"] >= 9999.5 else ""}>{so(d["khop_gt"], 0)}</div><div class="s">tỷ đồng, <b>{so(d["khop_kl"], 1)} triệu</b> cp, chưa gồm thỏa thuận</div></div>']
    a, n, m, y = c["rong"]
    o.append(f'<div><div class="k">{a}</div><div class="n th {m}">{n}</div><div class="s">{y}</div></div>')
    if "ngoai" in d:
        v = dau(d["ngoai"], 1 if abs(d["ngoai"]) < 100 else 0)
        o.append(f'<div><div class="k">Khối ngoại ròng</div><div class="n {mau(d["ngoai"])}"{" style=font-size:62px" if len(v) > 5 else ""}>{v}</div><div class="s">{c["ngoai"]}</div></div>')
    if "ps" in d:
        q = d["ps"]
        o.append(f'<div><div class="k">{q["ten"]}</div><div class="n th" style="font-size:66px;margin:13px 0 11px">{so(q["gia"], 1)}</div>'
                 f'<div class="s"><b class="{mau(q["pct"], 2)}">{dau(q["pct"], 2)}%</b>, basis <b>{dau(q["basis"], 2)}</b> điểm</div></div>')
    cot = "252px 226px 1fr 1fr" if len(o) == 4 else f"repeat({len(o)},1fr)"
    khoi = [f'<div class="hd"><div class="pill"><b>Phiên sáng</b><span>{thu_ngay} · 11:30</span></div><img src="data:image/png;base64,{LOGO}" alt="Weha"></div>',
            f'<div class="a"><div><div class="k">{c["nhan"]}</div><div class="n {"g" if d["chg"] > 0 else "r"}" style="font-size:{co}px;margin-left:-6px">{lon}</div>'
            f'<div class="n" style="font-size:40px;letter-spacing:-.04em;line-height:1.05">{c["dong2"]}</div><div class="s" style="line-height:1.34">{c["y"]}</div></div><div>{ve_duong(d, c)}</div></div>',
            f'<div class="b" style="grid-template-columns:{cot}">{"".join(o)}</div>']
    if "tk" in d:
        khoi.append(f'<div><div class="h">{c["tk"]} (gồm thỏa thuận)</div>{ve_tk(d)}<div class="nt">Tỷ đồng, HOSE, tính đến 11:30 của mỗi phiên. TB 1 tuần, 2 tuần, 1 tháng là 5, 10, 20 phiên trước.</div></div>')
    khoi.append(f'<div><div class="h">Bản đồ nhiệt cổ phiếu</div>{ve_nhiet(d)}</div>')
    khoi.append(f'<div><div class="h">{c["ng"]}</div><div class="sec">' + "".join(
        f'<div><span>{n}</span><b class="{mau(v)}">{dau(v)}%</b></div>' for n, v, _ in c["ng_ds"]) + "</div></div>")
    cap = lambda h, x, y, a, b, n: f'<div><div class="h">{h}</div><div class="c"><span class="r">{x}</span><span class="g">{y}</span></div>{ve_cap(a, b, n)}</div>'
    khoi.append('<div class="d">' + cap("Ai kéo, ai đỡ VN-Index (điểm)", "Đè xuống", "Kéo lên", d["de"], d["keo"], 2) +
                (cap("Khối ngoại giao dịch (tỷ đồng)", "Bán ròng", "Mua ròng", d["ngoai_ban"], d["ngoai_mua"], 1) if "ngoai" in d else "") + "</div>")
    khoi.append('<div class="f"><div><b>Nguyễn Hoài</b> · Weha · 0396 336 096 · @info.nguyenhoai</div><div style="font-size:17px">Số tạm tính, không phải khuyến nghị mua/bán</div></div>')
    return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Cập nhật phiên sáng ' + f'{dt.date.fromisoformat(d["ngay"]):%d/%m/%Y}' + '</title>'
            '<meta name="claude:search" content="Infographic dọc cập nhật phiên sáng chứng khoán Việt Nam: VN-Index, thanh khoản cùng giờ, bản đồ nhiệt 50 mã, ngành, mã kéo và đè chỉ số, khối ngoại.">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;500;600;700;800&display=swap">'
            f'<style>{CSS}</style></head><body><div id="p">' + "\n".join(khoi) +
            "</div><script>function f(){document.getElementById('p').style.zoom=Math.min(1,document.documentElement.clientWidth/1080)}addEventListener('resize',f);f()</script></body></html>")


def chup(html, png):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        g.route("**/*googleapis*/**", lambda r: r.abort())
        g.set_content(html)
        g.wait_for_timeout(300)
        kq = g.evaluate("""()=>{const p=document.getElementById('p'),k=[...p.children].map(e=>e.getBoundingClientRect());
          const w=[...p.querySelectorAll('.n,.k,.h,.sec span,.hd span')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!='inline').map(e=>e.textContent.trim());
          document.querySelectorAll('svg').forEach(s=>{const W=s.viewBox.baseVal.width;s.querySelectorAll('text').forEach(t=>{const b=t.getBBox();if(b.x<-2||b.x+b.width>W+2)w.push(t.textContent)})});
          return {cao:p.scrollHeight,cach:Math.min(...k.slice(1).map((r,i)=>r.top-k[i].bottom)),tran:w,font:document.fonts.check('700 20px Inter')}}""")
        g.screenshot(path=png)
        b.close()
    return kq


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--png", required=True); a.add_argument("--txt", required=True)
    a.add_argument("--luu"); a.add_argument("--tu"); a.add_argument("--html"); a.add_argument("--thu", action="store_true")
    a = a.parse_args()
    d = json.load(open(a.tu, encoding="utf-8")) if a.tu else lay_so(a.thu)
    if a.luu:
        json.dump(d, open(a.luu, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ngay = dt.date.fromisoformat(d["ngay"])
    thu_ngay = f"{THU[ngay.weekday()]}, {ngay:%d/%m/%Y}"
    c = cau_chu(d)
    html, txt = trang(d, c, thu_ngay), tin_nhan(d, thu_ngay.replace(",", ""))
    if a.html:
        open(a.html, "w", encoding="utf-8").write(html)
    kq = chup(html, a.png)
    open(a.txt, "w", encoding="utf-8").write(txt)
    for k, n in (("ngoai", "khối ngoại"), ("ps", "phái sinh"), ("tk", "thanh khoản")):
        if k not in d:
            canh_bao("thiếu mục " + n)
    if len(txt) > 900:
        canh_bao(f"tin nhắn dài {len(txt)} ký tự")
    print(f"ảnh {a.png} {os.path.getsize(a.png)} byte | tin nhắn {len(txt)} ký tự | khoảng cách khối nhỏ nhất {kq['cach']:.0f}px")
    if kq["cao"] > 1920 or kq["cach"] < 12 or kq["tran"]:
        thoat(5, f"bố cục tràn: {kq}")


if __name__ == "__main__":
    main()
