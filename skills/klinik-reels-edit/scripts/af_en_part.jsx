(function () {
    var LOG = [];
    function log(s) { LOG.push(s); }
    function flush() { var f = new File(D.log); f.encoding = "UTF-8"; f.open("w"); f.write(LOG.join("\n")); f.close(); }
    function T(L) { return L.property("ADBE Transform Group"); }
    function clearKeys(p) { while (p.numKeys > 0) p.removeKey(p.numKeys); }
    function setHold(p, list) {  // list [[t,v],...]
        for (var i = 0; i < list.length; i++) p.setValueAtTime(list[i][0], list[i][1]);
        for (i = 1; i <= p.numKeys; i++) p.setInterpolationTypeAtKey(i, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
    }
    function setLin(p, list) {
        for (var i = 0; i < list.length; i++) p.setValueAtTime(list[i][0], list[i][1]);
        for (i = 1; i <= p.numKeys; i++) p.setInterpolationTypeAtKey(i, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    }
    function animByName(L, nm) {
        var an = L.property("ADBE Text Properties").property("ADBE Text Animators");
        for (var i = 1; i <= an.numProperties; i++) if (an.property(i).name == nm) return an.property(i);
        return null;
    }
    function sel1(an) { return an.property("ADBE Text Selectors").property(1); }
    function findRectSize(g) {
        for (var i = 1; i <= g.numProperties; i++) {
            var p = g.property(i);
            if (p.matchName == "ADBE Vector Rect Size") return p;
            if (p.propertyType != PropertyType.PROPERTY) { var r = findRectSize(p); if (r) return r; }
        }
        return null;
    }
    try {
        var proj = app.project;
        if (!proj.file || proj.file.fsName != D.src) app.open(new File(D.src));
        proj = app.project;
        app.beginUndoGroup("AF EN");
        // ---- 1) kayıp dosyaları bağla (dosya adına göre) ----
        var byBase = {};
        for (var k in D.relink) { var b = k.split("/"); byBase[b[b.length - 1]] = D.relink[k]; }
        for (var i = 1; i <= proj.numItems; i++) {
            var it = proj.item(i);
            if (!(it instanceof FootageItem) || !it.file) continue;
            var bn = decodeURI(it.file.name);
            if (byBase[bn] !== undefined) {
                var nf = new File(byBase[bn]);
                if (nf.exists) { var nm = it.name; it.replace(nf); if (bn.indexOf("ssstik") < 0) it.name = nm; log("RELINK " + bn + " -> " + nf.fsName + " missing=" + it.footageMissing); }
                else log("YOK " + byBase[bn]);
            }
        }
        var miss = 0;
        for (i = 1; i <= proj.numItems; i++) { it = proj.item(i); if (it instanceof FootageItem && it.footageMissing) { miss++; log("HALA KAYIP " + it.name); } }
        log("kayıp kalan: " + miss);
        proj.save(proj.file);   // Türkçe AF.aep bağlanmış haliyle
        log("saved TR " + proj.file.fsName);

        // ---- 2) İngilizce altyazılar ----
        var comp = null;
        for (i = 1; i <= proj.numItems; i++) if (proj.item(i) instanceof CompItem && proj.item(i).name == D.comp) comp = proj.item(i);
        for (var c = 0; c < D.caps.length; c++) {
            var d = D.caps[c], L1s = [], L2s = [], CUs = [];
            for (var j = 1; j <= comp.numLayers; j++) {
                var nmL = comp.layer(j).name;
                if (nmL.indexOf(d.name + " L1") == 0) L1s.push(comp.layer(j));
                else if (nmL.indexOf(d.name + " L2") == 0) L2s.push(comp.layer(j));
                else if (nmL.indexOf(d.name + " imleç") == 0) CUs.push(comp.layer(j));
            }
            var oldS2 = null, newL2y = null;
            // L2 (kayan kelimeler)
            for (j = 0; j < L2s.length; j++) {
                var L = L2s[j];
                var tp = L.property("ADBE Text Properties").property("ADBE Text Document");
                var doc = tp.value; oldS2 = doc.fontSize;
                doc.text = d.l2; doc.fontSize = d.s2; tp.setValue(doc);
                newL2y = T(L).property("ADBE Position").value[1];
                var an = animByName(L, "Kayarak giriş");
                if (an) {
                    var is = sel1(an).property("ADBE Text Index Start");
                    var a = is.keyTime(1), bb = is.numKeys > 2 ? is.keyTime(is.numKeys - 1) : a;
                    var m = d.words2.length;
                    bb = Math.max(Math.min(bb, L.outPoint - 0.75, a + 0.28 * (m - 1)), a + 0.16 * (m - 1));
                    var cum = [0], tot = 0;
                    for (var w = 0; w < m - 1; w++) { tot += d.words2[w] + 1; cum.push(tot); }
                    clearKeys(is);
                    var tws = [];
                    for (w = 0; w < m; w++) tws.push(m > 1 ? a + (bb - a) * cum[w] / tot : a);
                    var ks = [];
                    for (w = 0; w < m; w++) {   // sürekli akış: kelimeler arası bekleme yok, boşluk uzunsa tut
                        ks.push([tws[w], w]);
                        if (w + 1 < m && tws[w + 1] - tws[w] > 0.32) ks.push([tws[w] + 0.30, w + 1]);
                    }
                    ks.push([tws[m - 1] + 0.30, m]);
                    setLin(is, ks);
                    sel1(an).property("ADBE Text Index End").setValue(m);
                }
                var ah = animByName(L, "Koyu mavi vurgu");
                if (ah) {
                    var s3 = sel1(ah);
                    s3.property("ADBE Text Index Start").setValue(d.hl ? d.hl[0] : 0);
                    s3.property("ADBE Text Index End").setValue(d.hl ? d.hl[1] : 0);
                } else if (d.hl) log("UYARI vurgu animatörü yok " + L.name);
                var r = L.sourceRectAtTime(L.outPoint - 0.12, false);
                log(L.name + " -> " + d.l2 + " | w=" + Math.round(r.width));
            }
            // L1 (typing) + imleç
            for (j = 0; j < L1s.length; j++) {
                L = L1s[j];
                tp = L.property("ADBE Text Properties").property("ADBE Text Document");
                doc = tp.value;
                doc.text = d.l1; doc.fontSize = d.s1; tp.setValue(doc);
                var pos = T(L).property("ADBE Position");
                var pv = pos.value;
                if (oldS2 !== null && newL2y !== null && Math.abs(pv[1] - (newL2y - 0.95 * oldS2)) < 4) {
                    pv = [pv[0], Math.round(newL2y - 0.95 * d.s2)]; pos.setValue(pv);
                }
                var ty = animByName(L, "Typing");
                var curKeys = [];
                if (ty) {
                    var si = sel1(ty).property("ADBE Text Index Start");
                    var tS = si.keyTime(1), tE = si.keyTime(si.numKeys);
                    var S = Math.max(tE - tS, 0.3), N = d.l1.length;
                    clearKeys(si);
                    var tk = [], cs = 0, lastT = -1, x0 = pv[0] - d.w1[N] / 2;
                    for (w = 0; w < d.words1.length; w++) {
                        var n = d.words1[w] + (w + 1 < d.words1.length ? 1 : 0);
                        var tw = tS + S * cs / N, tn = tS + S * (cs + n) / N;
                        var dt = Math.min(0.034, Math.max(0.012, (tn - tw) / Math.max(n, 1)));
                        for (var ch = 0; ch <= n; ch++) {
                            if (ch == n && w + 1 < d.words1.length) break;
                            var tt = tw + ch * dt; if (tt <= lastT) tt = lastT + 0.004; lastT = tt;
                            tk.push([tt, cs + ch]); curKeys.push([tt, x0 + d.w1[cs + ch] + d.s1 * 0.07]);
                        }
                        cs += n;
                    }
                    setHold(si, tk);
                    sel1(ty).property("ADBE Text Index End").setValue(N + 2);
                }
                for (var q = 0; q < CUs.length; q++) {
                    var cu = CUs[q];
                    if (CUs.length > 1 && L1s.length > 1 && q != j) continue;
                    var cp = T(cu).property("ADBE Position");
                    var cy = pv[1] - d.s1 * 0.33;
                    clearKeys(cp);
                    var ck = [];
                    for (var z = 0; z < curKeys.length; z++) ck.push([curKeys[z][0], [curKeys[z][1], cy]]);
                    setHold(cp, ck);
                    var op = T(cu).property("ADBE Opacity");
                    if (op.expression) op.expression = op.expression.replace(/var e=[0-9.]+;/, "var e=" + lastT.toFixed(3) + ";");
                    var rs = findRectSize(cu.property("ADBE Root Vectors Group"));
                    if (rs) rs.setValue([Math.round(d.s1 * 0.08), Math.round(d.s1 * 0.86)]);
                }
                r = L.sourceRectAtTime(L.outPoint - 0.05, false);
                log(L.name + " -> " + d.l1 + " | w=" + Math.round(r.width) + " imleç=" + CUs.length);
            }
            if (!L1s.length || !L2s.length) log("UYARI eksik katman " + d.name + " L1=" + L1s.length + " L2=" + L2s.length);
        }
        app.endUndoGroup();
        proj.save(new File(D.out));
        log("saved EN " + proj.file.fsName);
    } catch (e) { log("ERR " + e.toString() + " line " + e.line); }
    flush();
})();
