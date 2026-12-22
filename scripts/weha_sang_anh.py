#!/usr/bin/env python3
"""Bản tin sáng Weha, mẫu có hình (chốt 23/12/2026).
    python3 scripts/weha_sang_anh.py du_lieu.json THU_MUC_RA
Ra: THU_MUC_RA/<file_date>-1.png và <file_date>-2.png (2160x3840).
Mẫu dữ liệu: scripts/vi_du_sang_anh.json. Hình: assets/hinh/*.jpg.
Mã thoát: 0 ổn, 2 dữ liệu sai, 5 bố cục tràn."""
import base64, html, json, os, sys

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K, G, R, NV, Y, XAM = "#111", "#0B8A5B", "#D2362D", "#0E2457", "#EED951", "#9aa0ad"
MAU = {"+": G, "-": R, "o": K}


def loi(ma, s):
    print("LỖI:", s)
    sys.exit(ma)


def b64(p):
    return base64.b64encode(open(os.path.join(GOC, p), "rb").read()).decode()


def hinh(ten):
    p = f"assets/hinh/{ten}.jpg"
    if not os.path.exists(os.path.join(GOC, p)):
        co = ", ".join(sorted(x[:-4] for x in os.listdir(os.path.join(GOC, "assets/hinh")) if x.endswith(".jpg")))
        loi(2, f"không có hình '{ten}'. Đang có: {co}")
    return "data:image/jpeg;base64," + b64(p)


def so(x, n=2):
    return f"{abs(x):,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def dau(x, n=2):
    return ("+" if x > 0 else "−" if x < 0 else "") + so(x, n)


FONT = "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/otf;base64,{b64('assets/fonts/Inter-' + t + '.otf')})}}"
               for w, t in ((500, "Medium"), (600, "SemiBold"), (700, "Bold"), (800, "ExtraBold"), (900, "Black")))
CSS = FONT + f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;background:#fff;font-family:Inter,sans-serif;font-weight:500;color:{K};overflow:hidden}}
.pg{{height:1920px;padding:40px 46px 0;display:flex;flex-direction:column}}
.hd{{display:flex;align-items:center;gap:20px;flex:none}}.hd img{{height:64px}}
.bar{{background:{NV};border-radius:22px;height:84px;display:flex;align-items:center;justify-content:space-between;padding:0 28px;color:#fff;flex:1}}
.bar b{{font-weight:900;font-size:54px;letter-spacing:-.05em;display:flex;align-items:center;gap:14px;white-space:nowrap}}
.bar b:before{{content:'';width:36px;height:36px;border-radius:50%;background:{Y}}}
.bar span{{color:{Y};font-weight:800;font-size:19px;white-space:nowrap}}
.hero{{display:grid;grid-template-columns:1fr 1.08fr;gap:24px;margin-top:20px;flex:none}}
.hero .k{{font-size:21px;font-weight:700;color:#333}}
.hero .v{{font-size:98px;font-weight:900;letter-spacing:-.055em;line-height:1.14}}
.hero .c{{font-size:29px;font-weight:900;letter-spacing:-.02em}}
.hero p{{font-size:19.5px;line-height:1.36;margin-top:12px}}.hero p b{{font-weight:800}}
.br{{display:flex;height:24px;gap:3px;margin-top:14px;border-radius:6px;overflow:hidden}}
.brl{{display:flex;justify-content:space-between;font-size:17px;font-weight:800;margin-top:5px}}
.sh{{color:{NV};font-size:44px;font-weight:900;letter-spacing:-.045em;line-height:1;display:flex;align-items:center;gap:14px;margin:20px 0 2px;height:46px;flex:none;white-space:nowrap}}
.sh:before{{content:'';background:{Y};border-radius:5px;width:12px;height:40px;flex:none}}
.sh i{{flex:1;height:2px;background:#d9dce5;margin-left:6px}}
.g2{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin-top:10px;flex:1 1 auto}}
.cd{{background:#F3F4F8;border-radius:20px;display:flex;flex-direction:column;min-width:0;overflow:hidden}}
.im1{{flex:1 1 92px;min-height:92px;background-size:cover;display:flex;align-items:flex-end;padding:0 20px 9px}}
.im1 b{{color:#fff;font-weight:900;font-size:36px;letter-spacing:-.035em;line-height:1.05;white-space:nowrap}}
.tx{{padding:8px 20px 12px;flex:none}}
.sb{{font-size:18px;font-weight:600;line-height:1.25;color:#333}}
.nm{{font-weight:900;font-size:76px;letter-spacing:-.05em;line-height:1.14;white-space:nowrap}}
.nm small{{font-size:32px;letter-spacing:-.03em;margin-left:8px}}
.nm.t{{font-size:46px;line-height:1.1;margin:3px 0 7px}}
.dd{{font-size:18px;line-height:1.3;color:#222}}
.im{{display:block;font-weight:900;font-size:16.5px;margin-top:3px}}
.mb{{padding-top:7px}}
.mr{{display:grid;grid-template-columns:auto 1fr auto;gap:10px;align-items:center;margin-bottom:5px;font-size:15px;font-weight:700}}
.mr span{{min-width:72px}}.mr b{{font-weight:900}}
.mt{{height:20px;background:#dfe2ea}}.mt i{{display:block;height:100%}}
.wd{{padding:16px 22px 14px}}.wd .lb{{font-weight:900;font-size:30px;letter-spacing:-.04em;line-height:1.1}}
.wd svg{{width:100%;height:auto;display:block;margin-top:auto}}
.wide{{display:grid;grid-template-columns:1fr 1fr;border-radius:20px;overflow:hidden;margin-top:10px;flex:none}}
.wide .l{{padding:20px 24px 16px;background-size:cover;background-position:center;color:#fff}}
.wide .lb{{font-weight:900;font-size:38px;letter-spacing:-.04em;line-height:1.05}}
.wide .t{{font-weight:900;font-size:66px;letter-spacing:-.05em;line-height:1.08;margin:10px 0 12px;white-space:nowrap}}
.wide .dd{{font-size:21px;color:#fff}}.wide .im{{font-size:18.5px}}
.wide .r{{padding:24px 26px;display:flex;flex-direction:column;justify-content:center;background:#F3F4F8}}
.wide .h{{font-size:20px;font-weight:800;margin-bottom:8px}}
.wide .mr{{font-size:21px;margin-bottom:12px}}.wide .mr span{{min-width:52px}}.wide .mt{{height:32px}}
.cal{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));margin-top:10px;flex:none;border:2px solid {NV};border-radius:14px;overflow:hidden}}
.cal>div{{border-left:1.5px solid #d6d6d6}}.cal>div:first-child{{border-left:0}}
.cal .th{{background:{NV};color:#fff;font-weight:800;font-size:19px;padding:9px 12px}}
.cal .th small{{display:block;color:{Y};font-weight:900;font-size:36px;letter-spacing:-.04em;line-height:1.1}}
.cal .td .th{{background:{Y};color:{K}}}.cal .td .th small{{color:{K}}}
.cal .bd{{padding:10px 12px 4px}}
.cal p{{font-size:18.5px;line-height:1.28;margin-bottom:11px}}.cal p b{{display:block;font-weight:900;font-size:21px}}
.foot{{margin-top:auto;height:78px;display:flex;align-items:center;justify-content:space-between;flex:none}}
.foot .o{{width:44px;height:44px;border-radius:50%;background:{NV};color:#fff;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:20px}}
.foot .m{{display:flex;align-items:center;gap:12px;font-size:14.5px;font-weight:700;line-height:1.3}}
.foot .r{{text-align:right;font-size:11.5px;color:#444;line-height:1.3;max-width:540px}}
"""


def cot(ds, c):
    """ds: [[nhãn, giá trị, chữ hiển thị], ...]; hàng cuối tô màu chính, các hàng trước màu xám nếu so sánh."""
    m = max(abs(x[1]) for x in ds) or 1
    return '<div class="mb">' + "".join(
        f'<div class="mr"><span>{l}</span><div class="mt"><i style="width:{abs(v) / m * 100:.1f}%;background:{q}"></i></div><b>{t}</b></div>'
        for (l, v, t), q in zip(ds, c)) + "</div>"


def the(x):
    c = MAU[x.get("s", "o")]
    chu = not any(ch.isdigit() for ch in x["num"])
    b = x.get("bars")
    return (f'<div class="cd"><div class="im1" style="background-image:linear-gradient(180deg,rgba(8,18,45,0) 25%,rgba(8,18,45,.82) 100%),url({hinh(x["img"])});background-position:0 0,{x.get("pos", "50% 50%")}"><b class="fit">{x["name"]}</b></div>'
            f'<div class="tx"><div class="sb">{x["sub"]}</div><div class="nm fit{" t" if chu else ""}" style="color:{c}">{x["num"]}{"<small>" + x["unit"] + "</small>" if x.get("unit") else ""}</div><div class="dd">{x["desc"]}</div>'
            + (f'<span class="im">→ {x["impact"]}</span>' if x.get("impact") else "") + (cot(b, [XAM] * (len(b) - 1) + [c if c != K else NV]) if b else "") + "</div></div>")


def ve_vni(v, W=520, H=318):
    ds = v["series"]
    c = [x[1] for x in ds]
    n = len(c)
    buoc = next(s for s in (10, 20, 25, 50, 100, 200) if (max(c) - min(c)) / s <= 3.4)
    lo, hi = int(min(c) // buoc * buoc), int(-(-max(c) // buoc) * buoc)
    L, P, T, B = 48, 14, 52, 30
    X = lambda i: L + (W - L - P) * i / (n - 1)
    Yv = lambda q: T + (H - T - B) * (hi - q) / (hi - lo)
    k = 1
    len_ = c[-1] > c[-2]
    while k < n - 1 and (c[-1 - k] > c[-2 - k]) == len_:
        k += 1
    mau = G if len_ else R
    s = f'<svg viewBox="0 0 {W} {H}" width="100%">'
    pt = (c[-1] / c[-1 - k] - 1) * 100
    td = f'{k} phiên {"tăng" if len_ else "giảm"} liền: {dau(pt, 1)}%' if k > 1 else f'{n} phiên gần nhất'
    s += f'<text x="0" y="19" font-size="19" font-weight="900" fill="{mau if k > 1 else K}">{td}</text>'
    for g in range(lo, hi + 1, buoc):
        s += f'<line x1="{L}" x2="{W - P}" y1="{Yv(g):.1f}" y2="{Yv(g):.1f}" stroke="#ddd"/><text x="{L - 6}" y="{Yv(g) + 5:.1f}" font-size="13" font-weight="700" text-anchor="end">{so(g, 0)}</text>'
    diem = lambda a, b: " ".join(f"{X(i):.1f},{Yv(c[i]):.1f}" for i in range(a, b))
    s += f'<polyline points="{diem(0, n)}" fill="none" stroke="{K}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<polyline points="{diem(n - 1 - k, n)}" fill="none" stroke="{mau}" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>'
    for i in (0, n // 3, 2 * n // 3, n - 1):
        s += f'<text x="{X(i):.1f}" y="{H - 8}" font-size="13" font-weight="700" text-anchor="{"end" if i == n - 1 else "middle"}">{ds[i][0]}</text>'
    p = c.index(max(c))
    if p < n - 1:
        a = "end" if X(p) > W * .6 else "start"
        s += f'<circle cx="{X(p):.1f}" cy="{Yv(c[p]):.1f}" r="5"/><text x="{X(p) + (-9 if a == "end" else 9):.1f}" y="{Yv(c[p]) - 8:.1f}" font-size="15" font-weight="800" text-anchor="{a}">Đỉnh {so(c[p], 0)} ({ds[p][0]})</text>'
    return s + f'<circle cx="{X(n - 1):.1f}" cy="{Yv(c[-1]):.1f}" r="7" fill="{mau}" stroke="#fff" stroke-width="2.5"/></svg>'


def ve_the_gioi(ds, W=440, H=215):
    ds = sorted(ds, key=lambda x: -x[1])
    am, duong = max([-x[1] for x in ds if x[1] < 0] or [0]), max([x[1] for x in ds if x[1] > 0] or [0])
    tr, ph = 108 + (68 if am else 0), 72 if duong else 6
    sc = min((W - tr - ph) / ((am + duong) or 1), 60)
    z, rh = tr + am * sc, H / len(ds)
    s = f'<svg viewBox="0 0 {W} {H}">'
    for i, (k, v) in enumerate(ds):
        y, w, c = i * rh + rh / 2, abs(v) * sc, G if v > 0 else R
        s += f'<text x="0" y="{y + 6:.1f}" font-size="17" font-weight="800">{k}</text><rect x="{z if v > 0 else z - w:.1f}" y="{y - 10:.1f}" width="{w:.1f}" height="20" fill="{c}"/>'
        s += f'<text x="{z + w + 6 if v >= 0 else z - w - 6:.1f}" y="{y + 6:.1f}" font-size="17" font-weight="900" fill="{c if v else K}" text-anchor="{"start" if v >= 0 else "end"}">{dau(v)}%</text>'
    return s + f'<line x1="{z:.1f}" x2="{z:.1f}" y1="0" y2="{H}" stroke="{K}" stroke-width="2"/></svg>'


def muc(t):
    return f'<div class="sh">{t}<i></i></div>'


def trang(d, n, ten, than):
    return (f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="pg"><div class="hd"><div class="bar"><b>Bản tin sáng</b><span>{ten} · {d["date_short"]}</span></div>'
            f'<img src="data:image/png;base64,{b64("assets/weha-logo.png")}"></div>{than}<div class="foot"><div class="m"><div class="o">{n}</div><div>Bản tin sáng<br>Nguyễn Hoài · 0396 336 096</div></div>'
            '<div class="r">Hình ảnh mang tính minh họa. Số liệu mang tính tham khảo, không phải khuyến nghị mua/bán. Nhà đầu tư tự chịu trách nhiệm với quyết định của mình.</div></div></div></body></html>')


def trang1(d):
    v = d["vni"]
    c = G if v["chg"] > 0 else R if v["chg"] < 0 else K
    h = (f'<div class="hero"><div><div class="k">VN-Index phiên {v["phien"]}</div><div class="v fit" style="color:{c}">{so(v["close"])}</div><div class="c" style="color:{c}">{dau(v["chg"])} điểm · {dau(v["pct"])}%</div>'
         f'<div class="br"><i style="flex:{v["up"]};background:{G}"></i><i style="flex:{v["flat"]};background:#c3c8d3"></i><i style="flex:{v["down"]};background:{R}"></i></div>'
         f'<div class="brl"><span style="color:{G}">{v["up"]} tăng</span><span style="color:#555">{v["flat"]} đứng giá</span><span style="color:{R}">{v["down"]} giảm</span></div><p>{v["note"]}</p></div><div>{ve_vni(v)}</div></div>')
    tg = f'<div class="cd wd"><div class="lb">Thị trường thế giới</div><div class="sb">% thay đổi phiên gần nhất</div>{ve_the_gioi(d["world"])}</div>'
    return trang(d, 1, "Vĩ mô", h + muc("Quốc tế") + '<div class="g2">' + "".join(map(the, d["intl"])) + tg + "</div>"
                 + muc("Trong nước") + '<div class="g2">' + "".join(map(the, d["dom"])) + "</div>")


def trang2(d):
    s = muc("Doanh nghiệp đáng chú ý")
    x = d.get("lead")
    if x:
        c = MAU[x.get("s", "o")]
        nen = {"+": "4,45,30", "-": "60,8,4", "o": "10,24,60"}[x.get("s", "o")]
        s += (f'<div class="wide"><div class="l" style="background-image:linear-gradient(90deg,rgba({nen},.8),rgba({nen},.38)),url({hinh(x["img"])})"><div class="lb">{x["name"]}</div><div class="t fit">{x["title"]}</div><div class="dd">{x["desc"]}</div>'
              + (f'<span class="im">→ {x["impact"]}</span>' if x.get("impact") else "") + f'</div><div class="r"><div class="h">{x["chart_title"]}</div>{cot(x["bars"], [c if c != K else NV] * len(x["bars"]))}</div></div>')
    s += '<div class="g2">' + "".join(map(the, d["company"])) + "</div>"
    q = d["cal"]
    o = ""
    for thu, ng in q["days"]:
        it = "".join(f"<p><b>{m}</b>{t}</p>" for n, m, t in q["items"] if n == ng) or '<p style="color:#777">Không có sự kiện</p>'
        o += f'<div class="{"td" if ng == q["today"] else ""}"><div class="th">{thu}<small>{ng}</small></div><div class="bd">{it}</div></div>'
    return trang(d, 2, "Doanh nghiệp", s + muc(f'Lịch sự kiện tuần {q["week"]}') + f'<div class="cal">{o}</div>')


def kiem(d):
    if len(d["vni"]["series"]) < 10:
        loi(2, "vni.series cần ít nhất 10 phiên")
    if abs(d["vni"]["series"][-1][1] - d["vni"]["close"]) > .02:
        loi(2, "điểm cuối vni.series không khớp vni.close")
    if len(d["intl"]) % 2 != 1:
        loi(2, "intl phải có số thẻ lẻ (3), vì ô còn lại là biểu đồ thế giới")
    for k in ("dom", "company"):
        if len(d[k]) % 2:
            loi(2, f"{k} phải có số thẻ chẵn")
    if [m for n, m, t in d["cal"]["items"] if n not in [x[1] for x in d["cal"]["days"]]]:
        loi(2, "có sự kiện nằm ngoài tuần trong cal.days")


JS = """()=>{const w=[];document.querySelectorAll('.fit').forEach(e=>{const p=e.parentElement,cs=getComputedStyle(p);
const max=p.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);e.style.display='inline-block';let f=parseFloat(getComputedStyle(e).fontSize),g=f;
while(e.offsetWidth>max&&f>24){f-=1;e.style.fontSize=f+'px'}if(f<g*.6)w.push('chữ quá dài: '+e.textContent);if(e.classList.contains('nm')||e.classList.contains('v')||e.classList.contains('t'))e.style.display='block'});
document.querySelectorAll('.cal p b').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)w.push('lịch tràn: '+e.textContent)});
const ph=[...document.querySelectorAll('.im1')].map(e=>e.offsetHeight);
return {h:document.querySelector('.pg').scrollHeight,w,min:Math.min(...ph),max:Math.max(...ph)}}"""


def main():
    if len(sys.argv) < 3:
        loi(2, "cú pháp: weha_sang_anh.py du_lieu.json THU_MUC_RA")
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    try:
        kiem(d)
        tr = [trang1(d), trang2(d)]
    except KeyError as e:
        loi(2, f"thiếu khóa {e}")
    from playwright.sync_api import sync_playwright
    os.makedirs(sys.argv[2], exist_ok=True)
    tran = False
    with sync_playwright() as p:
        b = p.chromium.launch()
        for i, h in enumerate(tr, 1):
            g = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
            g.set_content(h)
            g.evaluate("document.fonts.ready")
            g.wait_for_timeout(300)
            k = g.evaluate(JS)
            f = os.path.join(sys.argv[2], f'{d["file_date"]}-{i}.png')
            g.screenshot(path=f)
            print(f"trang {i}: {f} {os.path.getsize(f)} byte | cao {k['h']}/1920 | hình trong thẻ cao {k['min']}-{k['max']}px")
            for x in k["w"]:
                print("  CẢNH BÁO:", x)
            if k["max"] > 260:
                print("  CẢNH BÁO: trang còn trống, nên thêm 2 thẻ")
            if k["h"] > 1920 or k["w"]:
                print(f"  TRÀN: dư {k['h'] - 1920}px, bớt impact/bars hoặc rút chữ")
                tran = True
        b.close()
    sys.exit(5 if tran else 0)


main()
