#!/usr/bin/env python3
"""把 Godot Web 导出目录切成适配 Cloudflare Pages 25MiB 单文件上限的分片站。
用法: python3 pack_pages.py <导出目录> <输出目录>
"""
import os, sys, shutil, json

SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/user/build/proj/build/web"
DST = sys.argv[2] if len(sys.argv) > 2 else "/home/user/build/site"
LIMIT = 24 * 1024 * 1024  # 24MiB，给 Pages 的 25MiB 留余量
import hashlib


def _vhash():
    h = hashlib.md5()
    for n in sorted(CHUNKED):
        pp = os.path.join(SRC, n)
        h.update(("%s:%d" % (n, os.path.getsize(pp))).encode())
        with open(pp, "rb") as f:
            while True:
                b = f.read(4 << 20)
                if not b:
                    break
                h.update(b)
    return h.hexdigest()[:8]


PARTS_DIR = "index.parts"  # 实际目录带内容指纹，便于永久缓存

CHUNKED = {
    "index.pck": "application/octet-stream",
    "index.wasm": "application/wasm",
}


def split(name, outdir):
    path = os.path.join(SRC, name)
    total = os.path.getsize(path)
    parts = []
    i = 0
    with open(path, "rb") as f:
        while True:
            data = f.read(LIMIT)
            if not data:
                break
            pn = "%s.%03d" % (name, i)
            with open(os.path.join(outdir, pn), "wb") as o:
                o.write(data)
            parts.append({"name": pn, "size": len(data)})
            i += 1
    return total, parts


def main():
    global PARTS_DIR
    PARTS_DIR = "index.parts/" + _vhash()
    if not os.path.isdir(os.path.join(SRC, PARTS_DIR)):
        os.makedirs(os.path.join(SRC, PARTS_DIR), exist_ok=True)
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    os.makedirs(DST)
    parts_dir = os.path.join(DST, PARTS_DIR)
    os.makedirs(parts_dir)

    meta = {}
    for name, mime in CHUNKED.items():
        total, parts = split(name, parts_dir)
        meta[name] = {"size": total, "mime": mime, "parts": parts}
        print("%s -> %d 片, %.1f MiB" % (name, len(parts), total / 1048576))

    shim = """<script>
/* 分片加载：把引擎请求的 index.pck / index.wasm 用多段流拼回来，绕开 Cloudflare Pages 单文件 25MiB 限制 */
(function(){
  var M = %s;
  var of = window.fetch ? window.fetch.bind(window) : null;
  if (!of) return;
  function stream(name, info){
    var i = 0;
    return new ReadableStream({
      pull: function(controller){
        if (i >= info.parts.length) { controller.close(); return Promise.resolve(); }
        var p = info.parts[i++];
        var u = '%s/' + p.name;
        return of(u).then(function(r){
          if (!r.ok) throw new Error('分片加载失败: ' + u + ' ' + r.status);
          return r.arrayBuffer();
        }).then(function(b){ controller.enqueue(new Uint8Array(b)); });
      }
    });
  }
  window.fetch = function(input, init){
    var url = (typeof input === 'string') ? input : (input && input.url) || '';
    var base = url.split('?')[0].split('#')[0].split('/').pop();
    var info = M[base];
    if (info) {
      return Promise.resolve(new Response(stream(base, info), {
        status: 200,
        headers: {'Content-Type': info.mime, 'Content-Length': String(info.size)}
      }));
    }
    return of(input, init);
  };
})();
</script>
""" % (json.dumps(meta, ensure_ascii=False, separators=(",", ":")), PARTS_DIR)

    html = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()
    tag = '<script src="index.js"></script>'
    assert tag in html, "index.html 结构变了"
    html = html.replace(tag, tag + "\n" + shim)
    open(os.path.join(DST, "index.html"), "w", encoding="utf-8").write(html)

    for f in sorted(os.listdir(SRC)):
        if f in CHUNKED or f == "index.html" or f == PARTS_DIR:
            continue
        p = os.path.join(SRC, f)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(DST, f))

    # Cloudflare Pages 缓存策略：分片和大文件走边缘+浏览器强缓存，index.html 不缓存
    headers = """/index.html
  Cache-Control: public, max-age=0, must-revalidate

/index.parts/*
  Cache-Control: public, max-age=31536000, immutable
  Access-Control-Allow-Origin: *

/*.wasm
  Cache-Control: public, max-age=31536000, immutable

/*.js
  Cache-Control: public, max-age=31536000, immutable
"""
    open(os.path.join(DST, "_headers"), "w").write(headers)

    files = os.listdir(parts_dir)
    total = sum(os.path.getsize(os.path.join(parts_dir, f)) for f in files)
    print("分片 %d 个，共 %.1f MiB；输出目录 %s" % (len(files), total / 1048576, DST))


if __name__ == "__main__":
    main()
