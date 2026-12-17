# -*- coding: utf-8 -*-
import os, json, urllib.request, pathlib, time, sys
BASE = os.environ.get("LINLAN_IMAGE_API", "").rstrip("/")
if not BASE:
    raise SystemExit("Set LINLAN_IMAGE_API to the local generation API base URL first.")
OUT = pathlib.Path(__file__).resolve().parent.parent / "planes" / "img"
OUT.mkdir(parents=True, exist_ok=True)
jobs = [
    ("linlan-zero-20261217", "zero.jpg", "1536x1024", "medium",
     "黑白极简主义摄影：漆黑空旷的大厅里，只有一把孤零零的旧木椅被头顶一盏微弱的聚光灯照亮。椅子正对镜头，四周的黑暗无穷无尽；光洁的地面只有椅子的倒影。空无一人，高对比，强烈的孤立与被抽空的感觉。画面里没有文字、没有数字、没有字母、没有招牌，没有水印，没有边框，没有人物，没有怪物。横幅构图，胶片颗粒。"),
    ("linlan-flesh-20261217", "flesh.jpg", "1536x1024", "medium",
     "一张令人不安的写实恐怖电影剧照，横幅构图。深夜的旧图书馆闭架书库，一条狭长过道。两侧高大的木书架变了形：木材湿润发亮，像层叠的牙龈和肌肉组织，书脊之间露出密密的一排排牙齿和黏液丝，有的书页像舌头一样搭在书架边缘。过道尽头是一盏昏暗的暖红色吊灯。地面铺着旧地毯，暗色水渍朝镜头淌来。没有任何人物；没有文字，没有水印，没有卡通。色调是极暗的猩红、焦褐和黑色，浅景深，胶片颗粒，压抑、令人反胃，像邪典恐怖电影的定格。"),
    ("linlan-mirror-20261217", "mirror.jpg", "1024x1024", "medium",
     "一张令人不安的写实心理恐怖图像，正方形构图。黑暗的、若有若无的镜面深处，一张没有表情的苍白人脸正对着屏幕外的观看者；脸的轮廓融在黑色里，眼睛是这片黑暗中唯一清楚的东西。在它的两侧与后方，隐约还有更多半张脸、更多睁开的眼睛，一排排朝画面前方凝视。冷白与暗红色的微光从屏幕外照来，像被老式显示器照亮的黑暗房间。没有血腥，没有文字、字母、数字或水印，没有卡通。克制、冷冰冰的凝视感，颗粒感胶片，浅景深。"),
]
report = []
for uid, name, size, quality, prompt in jobs:
    t0 = time.time()
    body = {"prompt": prompt, "size": size, "quality": quality, "output_format": "png"}
    req = urllib.request.Request(BASE + "/generate/image/generate/" + uid, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            data = json.loads(r.read().decode("utf-8"))
        print(name, "top keys", list(data.keys()), "elapsed", round(time.time()-t0, 1), flush=True)
        item = data.get("data", [{}])[0]
        url = item.get("url") or ""
        if not url:
            print(name, "NO URL", str(data)[:800], flush=True)
            report.append({"name": name, "ok": False, "raw": str(data)[:500]}); continue
        with urllib.request.urlopen(url, timeout=120) as u:
            content = u.read()
        (OUT / name).write_bytes(content)
        usage = data.get("usage") or {}
        report.append({"name": name, "ok": True, "usage": usage, "bytes": len(content), "seconds": round(time.time()-t0, 1)})
        print(name, "saved", len(content), "usage", json.dumps(usage, ensure_ascii=False)[:300], flush=True)
    except Exception as e:
        print(name, "ERROR", repr(e), flush=True)
        report.append({"name": name, "ok": False, "error": repr(e)})
(OUT.parent.parent / "docs" / "plane-art-log.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("DONE", flush=True)