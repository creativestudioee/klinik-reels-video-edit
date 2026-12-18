// QuantRadar 4 — editable AE build. Data in `D` (gen_qr4.py).
(function () {
    var LOG = [];
    function log(s) { LOG.push(s); }
    function flush() { var f = new File(D.log); f.open("w"); f.write(LOG.join("\n")); f.close(); }
    var FONT = "ProximaNova-Bold";
    var proj = app.project, comp, folder;

    // ---------- helpers ----------
    var impCache = {};
    function imp(path) {
        if (impCache[path]) return impCache[path];
        var it = proj.importFile(new ImportOptions(new File(path)));
        it.parentFolder = folder;
        impCache[path] = it;
        return it;
    }
    function tr(L, m) { return L.property("ADBE Transform Group").property(m); }
    function fx(L, match) { return L.property("ADBE Effect Parade").addProperty(match); }
    function nfx(L) { return L.property("ADBE Effect Parade").numProperties; }
    function fxp(L, i, n) { return L.property("ADBE Effect Parade").property(i).property(n); }
    function pct(p, v) { p.setValue(p.hasMax && p.maxValue > 100 ? v / 100 * p.maxValue : v); }
    function easeAll(p, idx, inf) {
        for (var d = 1; d <= 3; d++) {
            try {
                var a = [];
                for (var j = 0; j < d; j++) a.push(new KeyframeEase(0, inf));
                p.setTemporalEaseAtKey(idx, a, a);
                return;
            } catch (e) {}
        }
    }
    function keys(p, ks, defMode) {
        var ts = [], vs = [];
        for (var i = 0; i < ks.length; i++) { ts.push(ks[i][0]); vs.push(ks[i][1]); }
        p.setValuesAtTimes(ts, vs);
        for (i = 0; i < ks.length; i++) {
            var mode = ks[i][2] || defMode || "ease";
            var k = p.nearestKeyIndex(ks[i][0]);
            if (mode == "hold") {
                p.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.HOLD);
            } else if (mode == "ease") {
                p.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
                easeAll(p, k, 70);
            } else {
                p.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
            }
        }
    }
    function span(L, a, b) { L.inPoint = Math.max(0, a); L.outPoint = Math.min(D.dur, b); }
    function adjLayer(target, name, a, b) {
        var L = target.layers.addSolid([1, 1, 1], name, target.width, target.height, 1, target.duration);
        L.adjustmentLayer = true;
        span(L, a, b);
        return L;
    }
    function dropShadow(L, op, dist, soft) {
        fx(L, "ADBE Drop Shadow");
        var i = nfx(L);
        pct(fxp(L, i, 2), op);
        fxp(L, i, 4).setValue(dist);
        fxp(L, i, 5).setValue(soft);
    }
    function gaussian(L, v) {
        fx(L, "ADBE Gaussian Blur 2");
        var i = nfx(L);
        fxp(L, i, 1).setValue(v);
        fxp(L, i, 3).setValue(1);
        return i;
    }
    function gradient(L, size) {  // QuantRadar cyan -> violet, kept inside glyphs
        fx(L, "ADBE Ramp");
        var i = nfx(L);
        fxp(L, i, 1).setValue([0, -0.72 * size]);
        fxp(L, i, 2).setValue(D.grad[0]);
        fxp(L, i, 3).setValue([0, 0.10 * size]);
        fxp(L, i, 4).setValue(D.grad[1]);
        try {
            fxp(L, i, 1).expression = "var r = thisLayer.sourceRectAtTime(time, false); thisLayer.toComp([r.left + r.width / 2, r.top])";
            fxp(L, i, 3).expression = "var r = thisLayer.sourceRectAtTime(time, false); thisLayer.toComp([r.left + r.width / 2, r.top + r.height])";
        } catch (e) {}
        fx(L, "ADBE Set Matte3");
        fxp(L, nfx(L), 1).setValue(L.index);
    }
    function textLayer(target, d, opts) {
        opts = opts || {};
        var L = target.layers.addText(d.text);
        L.name = d.name;
        var tp = L.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tp.value;
        doc.resetCharStyle();
        doc.resetParagraphStyle();
        doc.font = FONT;
        doc.fontSize = d.size;
        doc.tracking = opts.tracking !== undefined ? opts.tracking : -25;
        doc.applyFill = opts.noFill ? false : true;
        doc.fillColor = opts.color || [1, 1, 1];
        if (opts.stroke) {
            doc.applyStroke = true; doc.strokeColor = opts.stroke[0]; doc.strokeWidth = opts.stroke[1]; doc.strokeOverFill = true;
        } else doc.applyStroke = false;
        doc.justification = d.just == "l" ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY;
        tp.setValue(doc);
        tr(L, "ADBE Position").setValue([d.x, d.y]);
        if (d["in"] !== undefined) span(L, d["in"], d.out);
        return L;
    }
    function wordBuild(L, d) {  // word-by-word: fade + blur->sharp + rise, keyed on Index start
        var anims = L.property("ADBE Text Properties").property("ADBE Text Animators");
        anims.addProperty("ADBE Text Animator");
        var an = anims.property(anims.numProperties);
        an.name = "Word build";
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Opacity").setValue(0);
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Blur");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Blur").setValue([d.size * 0.16, d.size * 0.16]);
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Position 3D");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Position 3D").setValue([0, d.size * 0.36, 0]);
        an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        an = anims.property(anims.numProperties);
        var sel = an.property("ADBE Text Selectors").property(1);
        var adv = sel.property("ADBE Text Range Advanced");
        adv.property("ADBE Text Range Units").setValue(2);
        adv.property("ADBE Text Range Type2").setValue(3);
        sel = anims.property(anims.numProperties).property("ADBE Text Selectors").property(1);
        sel.property("ADBE Text Index End").setValue(d.times.length);
        var ks = [], last = -1;
        for (var i = 0; i < d.times.length; i++) {
            var t0 = Math.max(d.times[i], last + 0.01), t1 = t0 + 0.24;
            ks.push([t0, i, "lin"]); ks.push([t1, i + 1, "lin"]);
            last = t1;
        }
        for (i = 1; i < ks.length; i++) if (ks[i][0] <= ks[i - 1][0]) ks[i][0] = ks[i - 1][0] + 0.005;
        keys(sel.property("ADBE Text Index Start"), ks);
    }
    function caption(target, d) {
        var L = textLayer(target, d);
        wordBuild(L, d);
        if (d.grad) gradient(L, d.size);
        dropShadow(L, 60, 3, d.size * 0.28);
        keys(tr(L, "ADBE Opacity"), [[d.out - 0.10, 100], [d.out, 0]]);
        return L;
    }
    function shapeLayer(target, name, pos) {
        var L = target.layers.addShape();
        L.name = name;
        tr(L, "ADBE Position").setValue(pos);
        return L;
    }
    function group(L) { var r = L.property("ADBE Root Vectors Group"); r.addProperty("ADBE Vector Group"); return r.numProperties; }
    function gv(L, gi) { return L.property("ADBE Root Vectors Group").property(gi).property("ADBE Vectors Group"); }
    function addRect(L, gi, size, pos, r) {
        gv(L, gi).addProperty("ADBE Vector Shape - Rect");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Rect Size").setValue(size);
        p.property("ADBE Vector Rect Position").setValue(pos);
        p.property("ADBE Vector Rect Roundness").setValue(r);
    }
    function addEllipse(L, gi, w, h) {
        gv(L, gi).addProperty("ADBE Vector Shape - Ellipse");
        gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Ellipse Size").setValue([w, h === undefined ? w : h]);
    }
    function addPath(L, gi, pts, closed) {
        gv(L, gi).addProperty("ADBE Vector Shape - Group");
        var s = new Shape(); s.vertices = pts; s.closed = !!closed;
        gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Shape").setValue(s);
    }
    function addFill(L, gi, col, op) {
        gv(L, gi).addProperty("ADBE Vector Graphic - Fill");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Fill Color").setValue(col);
        p.property("ADBE Vector Fill Opacity").setValue(op);
    }
    function addStroke(L, gi, col, w, op) {
        gv(L, gi).addProperty("ADBE Vector Graphic - Stroke");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Stroke Color").setValue(col);
        p.property("ADBE Vector Stroke Width").setValue(w);
        p.property("ADBE Vector Stroke Opacity").setValue(op);
        try { p.property("ADBE Vector Stroke Line Cap").setValue(2); p.property("ADBE Vector Stroke Line Join").setValue(2); } catch (e) {}
    }
    function gtr(L, gi, m) { return L.property("ADBE Root Vectors Group").property(gi).property("ADBE Vector Transform Group").property(m); }
    function maskRect(L, x0, y0, x1, y1, feather) {
        var m = L.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        var s = new Shape(); s.vertices = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; s.closed = true;
        m.property("ADBE Mask Shape").setValue(s);
        m.property("ADBE Mask Feather").setValue([feather, feather]);
        return m;
    }
    function fadeInOut(L, a, b, fi, fo, peak) {
        peak = peak === undefined ? 100 : peak;
        keys(tr(L, "ADBE Opacity"), [[a, 0], [a + fi, peak], [b - fo, peak], [b, 0]]);
    }
    function find(n) { for (var i = 1; i <= proj.numItems; i++) if (proj.item(i).name == n) return proj.item(i); return null; }
    function step(name, f) {
        try { f(); log("ok  " + name); } catch (e) { log("ERR " + name + ": " + e.toString() + " (line " + e.line + ")"); }
    }

    // ---------- build ----------
    app.beginUndoGroup("QuantRadar 4 build");
    var old = find("QR4_EDIT"); if (old) old.remove();
    var oldF = find("QR4 EDIT assets"); if (oldF) oldF.remove();
    folder = proj.items.addFolder("QR4 EDIT assets");
    comp = proj.items.addComp("QR4_EDIT", 1080, 1920, 1, D.dur, D.fps);
    comp.parentFolder = folder;
    comp.bgColor = [0, 0, 0];
    var ham = imp(D.ham);

    function hamTransform(L) {
        tr(L, "ADBE Anchor Point").setValue([1080, 1536]);
        tr(L, "ADBE Position").setValue([540, 768]);
        var ks = [];
        for (var i = 0; i < D.hamScale.length; i++) ks.push([D.hamScale[i][0], [D.hamScale[i][1], D.hamScale[i][1]], D.hamScale[i][2]]);
        keys(tr(L, "ADBE Scale"), ks, "lin");
    }

    // audio first so it sits at the bottom
    step("Audio: voice + music + SFX", function () {
        var v = comp.layers.add(imp(D.assets + "voice.wav"));
        v.name = "SES (temizlenmiş, -14 LUFS)";
        var mus = comp.layers.add(imp(D.assets + D.music.file));
        mus.name = "MÜZİK (kapatırsan müziksiz versiyon)";
        mus.startTime = -D.music.offset;
        span(mus, 0, D.dur);
        var db = D.music.db;
        keys(mus.property("ADBE Audio Group").property("ADBE Audio Levels"),
             [[0, [-50, -50]], [0.4, [db, db]], [D.dur - 0.8, [db, db]], [D.dur, [-60, -60]]]);
        for (var i = 0; i < D.sfx.length; i++) {
            var L = comp.layers.add(imp(D.assets + D.sfx[i][0]));
            L.name = "SFX " + D.sfx[i][0].replace(".mp3", "") + " @" + D.sfx[i][1];
            L.startTime = D.sfx[i][1];
            L.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([D.sfx[i][2], D.sfx[i][2]]);
        }
    });

    var hamL;
    step("HAM + subtle zoom per jump cut", function () {
        hamL = comp.layers.add(ham);
        hamL.name = "HAM (her kesimde hafif zoom)";
        hamL.audioEnabled = false;
        hamTransform(hamL);
    });

    function topTint(name, a, b, op) {
        var s = comp.layers.addSolid(D.navy, name, 1080, 1920, 1, D.dur);
        span(s, a, b);
        maskRect(s, -50, -50, 1130, 820, 260);
        keys(tr(s, "ADBE Opacity"), [[a, 0], [a + 0.3, op], [b - 0.1, op], [b, 0]]);
        return s;
    }

    step("HOOK: STOP OLDUM duvarı (adamın arkasında)", function () {
        topTint("HOOK arka plan koyulaştırma", 0, 3.30, 62);
        var rows = [[250, -80, -460, true], [450, -520, -140, false], [650, -160, -540, true]];
        for (var i = 0; i < rows.length; i++) {
            var r = rows[i];
            var L = textLayer(comp, { name: "HOOK duvar satır " + (i + 1), text: "STOP OLDUM • STOP OLDUM • STOP OLDUM", size: 190, x: 0, y: r[0], just: "l" },
                              r[3] ? { tracking: -10 } : { tracking: -10, noFill: true, stroke: [[1, 1, 1], 4] });
            span(L, 0, 3.30);
            keys(tr(L, "ADBE Position"), [[0, [r[1], r[0]]], [3.30, [r[2], r[0]]]], "lin");
            if (r[3]) { gradient(L, 190); keys(tr(L, "ADBE Opacity"), [[0, 0], [0.4, 92], [3.2, 92], [3.30, 0]]); }
            else keys(tr(L, "ADBE Opacity"), [[0, 0], [0.4, 55], [3.2, 55], [3.30, 0]]);
        }
    });

    step("COVER (QuantRadar AI) masthead 25.42", function () {
        var a = 25.42, b = 26.44;
        topTint("COVER arka plan koyulaştırma", a, b, 70);
        var t = textLayer(comp, { name: "COVER masthead QUANTRADAR", text: "QUANTRADAR", size: 140, x: 540, y: 600 }, { tracking: -15 });
        span(t, a, b);
        gradient(t, 140);
        keys(tr(t, "ADBE Scale"), [[a, [112, 112]], [a + 0.5, [100, 100]], [b, [97, 97]]]);
        keys(tr(t, "ADBE Opacity"), [[a, 0], [a + 0.25, 100], [b - 0.08, 100], [b, 0]]);
        var s = textLayer(comp, { name: "COVER alt satır", text: "AI  •  YAPAY ZEKA İLE PİYASA ANALİZİ  •  SAYI 04", size: 28, x: 540, y: 655 }, { tracking: 60 });
        span(s, a, b);
        keys(tr(s, "ADBE Opacity"), [[a + 0.15, 0], [a + 0.4, 85], [b - 0.08, 85], [b, 0]]);
        var fr = shapeLayer(comp, "COVER ince çerçeve", [540, 960]);
        var gi = group(fr); addRect(fr, gi, [1000, 1840], [0, 0], 0); addStroke(fr, gi, [1, 1, 1], 2, 45);
        span(fr, a, b);
        keys(tr(fr, "ADBE Opacity"), [[a, 0], [a + 0.3, 100], [b - 0.08, 100], [b, 0]]);
    });

    step("Maskeli konuşmacı (hook + cover)", function () {
        var segs = [["mask_hook.mp4", 0, 0, 3.30, "HOOK"], ["mask_qr.mp4", 25.30, 25.42, 26.44, "COVER"]];
        for (var i = 0; i < segs.length; i++) {
            var sg = segs[i];
            var m = comp.layers.add(imp(D.assets + sg[0]));
            m.name = sg[4] + " maske (Vision, yumuşatılmış)";
            m.startTime = sg[1];
            tr(m, "ADBE Anchor Point").setValue([1080, 1536]);
            hamTransform(m);
            span(m, sg[2], sg[3]);
            var s = comp.layers.add(ham);
            s.name = sg[4] + " konuşmacı (maskeli)";
            s.audioEnabled = false;
            hamTransform(s);
            span(s, sg[2], sg[3]);
            s.setTrackMatte(m, TrackMatteType.LUMA);
        }
    });

    var bgComp;
    step("Marka arka planı (navy + mor/cyan ışık)", function () {
        bgComp = proj.items.addComp("BG_QuantRadar", 1080, 1920, 1, D.dur, D.fps);
        bgComp.parentFolder = folder;
        var s = bgComp.layers.addSolid(D.navy, "navy", 1080, 1920, 1, D.dur);
        fx(s, "ADBE Ramp");
        fxp(s, 1, 1).setValue([540, 0]); fxp(s, 1, 2).setValue([0.045, 0.05, 0.16]);
        fxp(s, 1, 3).setValue([540, 1920]); fxp(s, 1, 4).setValue([0.01, 0.012, 0.035]);
        var orbs = [["mor ışık", D.violet, [180, 520], [320, 640], 1000], ["cyan ışık", D.cyan, [930, 1380], [800, 1260], 900]];
        for (var i = 0; i < orbs.length; i++) {
            var o = shapeLayer(bgComp, orbs[i][0], orbs[i][2]);
            var gi = group(o); addEllipse(o, gi, orbs[i][4]); addFill(o, gi, orbs[i][1], 100);
            gaussian(o, 260);
            tr(o, "ADBE Opacity").setValue(42);
            keys(tr(o, "ADBE Position"), [[0, orbs[i][2]], [D.dur / 2, orbs[i][3]], [D.dur, orbs[i][2]]]);
        }
        var g = bgComp.layers.addSolid([1, 1, 1], "grid", 1080, 1920, 1, D.dur);
        fx(g, "ADBE Grid");
        try { fxp(g, 1, 2).setValue(2); fxp(g, 1, 3).setValue([1080 / 9, 1080 / 9]); } catch (e) {}
        try {
            var ep = g.property("ADBE Effect Parade").property(1);
            for (var k = 1; k <= ep.numProperties; k++) {
                var nm = ep.property(k).name;
                if (nm == "Width" || nm == "Genişlik") ep.property(k).setValue(120);
                if (nm == "Border" || nm == "Kenarlık") ep.property(k).setValue(2);
            }
        } catch (e) {}
        tr(g, "ADBE Opacity").setValue(6);
        maskRect(g, 0, 0, 1080, 1920, 0);
        var vg = bgComp.layers.addSolid([0, 0, 0], "vinyet", 1080, 1920, 1, D.dur);
        var m = maskRect(vg, 60, 120, 1020, 1800, 420);
        m.inverted = true;
        tr(vg, "ADBE Opacity").setValue(70);

        for (i = 0; i < D.aspans.length; i++) {
            var a = D.aspans[i][0], b = D.aspans[i][1];
            var bl = adjLayer(comp, "A " + (i + 1) + " arka plan blur", a - 0.1, b + 0.1);
            gaussian(bl, 70);
            keys(fxp(bl, 1, 1), [[a - 0.1, 0], [a + 0.12, 70], [b - 0.12, 70], [b + 0.1, 0]]);
            var L = comp.layers.add(bgComp);
            L.name = "A " + (i + 1) + " marka arka planı";
            span(L, a - 0.1, b + 0.1);
            keys(tr(L, "ADBE Opacity"), [[a - 0.1, 0], [a + 0.1, 86], [b - 0.1, 86], [b + 0.1, 0]]);
        }
    });

    // ---- 3D phones from the user's template (Phone.aep imported as _REF_Phone3D) ----
    function dupChain(n, label) {
        var scene = find("Smartphone_0" + n), pre = find("Smartphone_0" + n + "_PreComp"), ph = find("Placeholder_0" + n);
        var s2 = scene.duplicate(), p2 = pre.duplicate(), h2 = ph.duplicate();
        s2.name = "QR4 " + label + " (sahne)"; p2.name = "QR4 " + label + " (3D)"; h2.name = "QR4 " + label + " EKRAN";
        s2.parentFolder = folder; p2.parentFolder = folder; h2.parentFolder = folder;
        for (var j = 1; j <= s2.numLayers; j++) if (s2.layer(j).source && s2.layer(j).source.id == pre.id) s2.layer(j).replaceSource(p2, false);
        for (j = 1; j <= p2.numLayers; j++) if (p2.layer(j).source && p2.layer(j).source.id == ph.id) p2.layer(j).replaceSource(h2, false);
        for (j = 1; j <= h2.numLayers; j++) h2.layer(j).enabled = false;
        return { scene: s2, screen: h2 };
    }
    for (var pi = 0; pi < D.phones3d.length; pi++) step("3D telefon " + (pi + 1), function () {
        var P = D.phones3d[pi];
        var ch = dupChain(P.scene, "Telefon " + (pi + 1));
        var bg = ch.screen.layers.addSolid([1, 1, 1], "ekran beyaz", 1242, 2648, 1, ch.screen.duration);
        bg.moveToEnd();
        for (var c = 0; c < P.clips.length; c++) {
            var cl = ch.screen.layers.add(imp(D.assets + P.clips[c][0]));
            cl.name = P.clips[c][0];
            cl.startTime = P.clips[c][1];
            if (P.clips[c][2]) cl.stretch = P.clips[c][2];
            var nxt = c + 1 < P.clips.length ? P.clips[c + 1][1] : ch.screen.duration;
            span(cl, P.clips[c][1], nxt);
        }
        var L = comp.layers.add(ch.scene);
        L.name = P.name;
        L.startTime = P.a - P.t0;
        span(L, P.a - 0.08, P.b + 0.08);
        var cen = D.centers[P.scene];
        tr(L, "ADBE Anchor Point").setValue(cen);
        keys(tr(L, "ADBE Position"), [[P.a - 0.08, [P.x, P.y + 90]], [P.a + 0.35, [P.x, P.y]], [P.b, [P.x, P.y - 20]]]);
        keys(tr(L, "ADBE Scale"), [[P.a - 0.08, [P.s * 0.9, P.s * 0.9]], [P.a + 0.35, [P.s, P.s]], [P.b, [P.s * 1.03, P.s * 1.03]]]);
        keys(tr(L, "ADBE Opacity"), [[P.a - 0.08, 0], [P.a + 0.14, 100], [P.b - 0.06, 100], [P.b + 0.08, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[P.a - 0.08, 26], [P.a + 0.28, 0], [P.b - 0.06, 0], [P.b + 0.08, 18]]);
        dropShadow(L, 60, 26, 90);
    });

    // ---- flat phone mockup (drawn) ----
    function flatPhone(name, file, dur, remap) {
        var c = proj.items.addComp(name, 1080, 1920, 1, dur, D.fps);
        c.parentFolder = folder;
        var sw = 640, sh = Math.round(640 * 2648 / 1242), cy = 830;
        var body = shapeLayer(c, "telefon gövde", [540, cy]);
        var gi = group(body); addRect(body, gi, [sw + 40, sh + 40], [0, 0], 98); addFill(body, gi, [0.05, 0.055, 0.09], 100);
        addStroke(body, gi, [0.32, 0.34, 0.45], 3, 100);
        var cl = c.layers.add(imp(D.assets + file));
        cl.name = "EKRAN " + file;
        tr(cl, "ADBE Position").setValue([540, cy]);
        tr(cl, "ADBE Scale").setValue([sw / 1242 * 100, sw / 1242 * 100]);
        if (remap) {
            cl.timeRemapEnabled = true;
            var tp = cl.property("ADBE Time Remapping"), ks = [];
            for (var i = 0; i < remap.length; i++) ks.push([remap[i][0], remap[i][1], "lin"]);
            keys(tp, ks, "lin");
        }
        span(cl, 0, dur);
        var mt = shapeLayer(c, "ekran maskesi", [540, cy]);
        gi = group(mt); addRect(mt, gi, [sw, sh], [0, 0], 78); addFill(mt, gi, [1, 1, 1], 100);
        mt.moveBefore(cl);
        cl.setTrackMatte(mt, TrackMatteType.ALPHA);
        var isl = shapeLayer(c, "dynamic island", [540, cy - sh / 2 + 34]);
        gi = group(isl); addRect(isl, gi, [170, 46], [0, 0], 23); addFill(isl, gi, [0, 0, 0], 100);
        var gl = shapeLayer(c, "cam yansıma", [540, cy]);
        gi = group(gl); addPath(gl, gi, [[-sw / 2, -sh / 2], [sw * 0.1, -sh / 2], [-sw / 2, sh * 0.15]], true); addFill(gl, gi, [1, 1, 1], 100);
        tr(gl, "ADBE Opacity").setValue(5);
        return c;
    }

    step("Düz telefon · risk (pull-back + digital zoom)", function () {
        var a = 17.20, b = 21.34;
        var c = flatPhone("QR4 Düz Telefon · risk", "app_risk.mp4", b - a + 0.2, [[0, 0], [2.6, 1.75], [4.34, 1.95]]);
        var L = comp.layers.add(c);
        L.name = "DÜZ TELEFON · risk seviyeleri / stop loss";
        L.startTime = a - 0.1; span(L, a - 0.1, b + 0.1);
        var ax = [540, 931];
        tr(L, "ADBE Anchor Point").setValue(ax);
        keys(tr(L, "ADBE Position"), [[a, ax], [19.9, ax], [20.45, [540, 400]], [b, [540, 385]]]);
        keys(tr(L, "ADBE Scale"), [[a - 0.1, [300, 300]], [a + 0.55, [100, 100]], [19.9, [102, 102]], [20.45, [160, 160]], [b, [166, 166]]]);
        keys(tr(L, "ADBE Opacity"), [[a - 0.1, 0], [a + 0.1, 100], [b - 0.06, 100], [b + 0.1, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[a - 0.1, 30], [a + 0.4, 0], [19.9, 0], [20.1, 6], [20.4, 0]]);
        dropShadow(L, 60, 24, 90);
    });

    step("Çizgi grafiği (çizgiye değil)", function () {
        var a = 23.00, b = 23.98;
        var pts = [[-60, 1060], [80, 990], [170, 1040], [260, 900], [350, 960], [430, 820], [520, 880], [610, 700],
                   [700, 760], [790, 600], [880, 650], [980, 470], [1140, 420]];
        var cols = [[D.violet, 16, 35, 40], [D.cyan, 9, 100, 0]];
        for (var i = 0; i < cols.length; i++) {
            var L = shapeLayer(comp, i ? "grafik çizgi" : "grafik çizgi gölge", [0, 40 * (1 - i)]);
            var gi = group(L); addPath(L, gi, pts, false); addStroke(L, gi, cols[i][0], cols[i][1], cols[i][2]);
            gv(L, gi).addProperty("ADBE Vector Filter - Trim");
            keys(gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Trim End"), [[a + 0.02, 0], [a + 0.78, 100]]);
            span(L, a, b);
            if (cols[i][3]) gaussian(L, cols[i][3]);
            else { fx(L, "ADBE Glo2"); }
            keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.1, 100], [b - 0.1, 100], [b, 0]]);
        }
    });

    step("Düz telefon · derinlik (zoom-through)", function () {
        var a = 23.94, b = 25.42;
        var c = flatPhone("QR4 Düz Telefon · derinlik", "app_depth.mp4", b - a + 0.2, null);
        var L = comp.layers.add(c);
        L.name = "DÜZ TELEFON · piyasa derinliği (Balina takibi)";
        L.startTime = a - 0.04; span(L, a - 0.04, b + 0.08);
        tr(L, "ADBE Anchor Point").setValue([540, 830]);
        tr(L, "ADBE Position").setValue([540, 830]);
        keys(tr(L, "ADBE Scale"), [[a - 0.04, [260, 260]], [a + 0.36, [100, 100]], [b, [107, 107]]]);
        keys(tr(L, "ADBE Opacity"), [[a - 0.04, 0], [a + 0.08, 100], [b - 0.04, 100], [b + 0.08, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[a - 0.04, 40], [a + 0.32, 0]]);
        dropShadow(L, 60, 24, 90);
    });

    function card(file, name, a, b, pos, sc, rot, shadow) {
        var L = comp.layers.add(imp(D.assets + file));
        L.name = name;
        span(L, a, b);
        keys(tr(L, "ADBE Position"), [[a, [pos[0], pos[1] + 70]], [a + 0.3, pos], [b, [pos[0], pos[1] - 18]]]);
        keys(tr(L, "ADBE Scale"), [[a, [sc * 0.92, sc * 0.92]], [a + 0.3, [sc, sc]], [b, [sc * 1.02, sc * 1.02]]]);
        tr(L, "ADBE Rotate Z").setValue(rot);
        keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.12, 100], [b, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[a, 22], [a + 0.24, 0]]);
        dropShadow(L, shadow || 55, 18, 60);
        return L;
    }

    step("UI kartları (stop / para akışı / slogan)", function () {
        card("card_stop.png", "KART · Stop Loss + Risk/Ödül", 1.42, 3.28, [790, 900], 46, -4);
        card("card_paraakisi.png", "KART · Para Akışı (emir akışı)", 14.86, 16.0, [830, 1010], 33, 3);
        card("card_post.png", "KART · Piyasayı okur, sinyali üretir, kararı sana bırakır", 31.16, 32.1, [540, 300], 78, 0, 65);
    });

    step("QuantRadar AI logo anı (9.86)", function () {
        var a = 9.86, b = 11.0;
        var ic = comp.layers.add(imp(D.assets + "logo_icon.png"));
        ic.name = "LOGO ikon (QuantRadar AI dediği an)";
        span(ic, a, b);
        tr(ic, "ADBE Position").setValue([540, 205]);
        keys(tr(ic, "ADBE Scale"), [[a, [30, 30]], [a + 0.35, [50, 50]], [b, [53, 53]]]);
        keys(tr(ic, "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.1, 100], [b, 0]]);
        fx(ic, "ADBE Glo2");
        var t = textLayer(comp, { name: "LOGO yazı QuantRadar AI", text: "QuantRadar AI", size: 92, x: 540, y: 430 }, { tracking: -20 });
        span(t, a + 0.08, b);
        wordBuild(t, { size: 92, times: [a + 0.1, a + 0.52] });
        gradient(t, 92);
        dropShadow(t, 65, 3, 26);
        keys(tr(t, "ADBE Opacity"), [[b - 0.1, 100], [b, 0]]);
    });

    step("Check list (glass panel)", function () {
        var C = D.checklist, bx = C.box, w = bx[2] - bx[0], h = bx[3] - bx[1];
        var cx = (bx[0] + bx[2]) / 2, cy = (bx[1] + bx[3]) / 2;
        var a = C.a, b = C.out;
        var matte = shapeLayer(comp, "CHECK panel matte", [cx, cy]);
        var gi = group(matte); addRect(matte, gi, [w, h], [0, 0], 46); addFill(matte, gi, [1, 1, 1], 100);
        span(matte, a, b);
        var blur = adjLayer(comp, "CHECK panel buzlu cam", a, b);
        fx(blur, "ADBE Box Blur2"); fxp(blur, nfx(blur), 1).setValue(28); fxp(blur, nfx(blur), 2).setValue(3);
        try { fxp(blur, 1, 4).setValue(1); } catch (e) {}
        blur.setTrackMatte(matte, TrackMatteType.ALPHA);
        var S = shapeLayer(comp, "CHECK panel", [cx, cy]);
        gi = group(S); addRect(S, gi, [w, h], [0, 0], 46); addFill(S, gi, D.glassCol, 55); addStroke(S, gi, [1, 1, 1], 2, 30);
        span(S, a, b);
        dropShadow(S, 45, 10, 48);
        var lays = [matte, S];
        for (var i = 0; i < lays.length; i++) {
            keys(tr(lays[i], "ADBE Position"), [[a, [cx, cy + 80]], [a + 0.32, [cx, cy]], [b, [cx, cy - 10]]]);
            keys(tr(lays[i], "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.15, 100], [b, 0]]);
        }
        for (i = 0; i < C.rows.length; i++) {
            var R = C.rows[i], ry = bx[1] + 78 + i * 104, t = R[1];
            var ic = shapeLayer(comp, "CHECK " + (i + 1) + " ikon", [190, ry - 18]);
            span(ic, a, b);
            var g1 = group(ic); addEllipse(ic, g1, 62); addStroke(ic, g1, [1, 1, 1], 3, 45);
            var g2 = group(ic); addEllipse(ic, g2, 62); addFill(ic, g2, D.cyan, 100);
            var g3 = group(ic); var r = 30;
            addPath(ic, g3, [[-0.42 * r, 0.02 * r], [-0.1 * r, 0.34 * r], [0.46 * r, -0.32 * r]], false);
            addStroke(ic, g3, [1, 1, 1], 6, 100);
            gv(ic, g3).addProperty("ADBE Vector Filter - Trim");
            keys(gv(ic, g3).property(gv(ic, g3).numProperties).property("ADBE Vector Trim End"), [[t + 0.08, 0], [t + 0.34, 100]]);
            keys(gtr(ic, g2, "ADBE Vector Scale"), [[t - 0.02, [0, 0]], [t + 0.22, [100, 100]]]);
            keys(tr(ic, "ADBE Opacity"), [[a + 0.1, 0], [a + 0.3, 100], [b - 0.15, 100], [b, 0]]);
            var T = textLayer(comp, { name: "CHECK " + (i + 1) + " " + R[0], text: R[0], size: 54, x: 250, y: ry, just: "l" }, { tracking: -15 });
            span(T, a, b);
            var wt = []; for (var q = 0; q < R[0].split(" ").length; q++) wt.push(t + q * 0.07);
            wordBuild(T, { size: 54, times: wt });
            keys(tr(T, "ADBE Opacity"), [[b - 0.15, 100], [b, 0]]);
            dropShadow(T, 50, 2, 12);
        }
    });

    step("Alt koyu geçiş (beyaz telefonda altyazı okunsun)", function () {
        var fs = [[17.10, 21.44], [23.90, 25.50]];
        for (var i = 0; i < fs.length; i++) {
            var s = comp.layers.addSolid(D.navy, "Altyazı zemini " + (i + 1), 1080, 1920, 1, D.dur);
            span(s, fs[i][0], fs[i][1]);
            maskRect(s, -100, 1600, 1180, 2100, 190);
            keys(tr(s, "ADBE Opacity"), [[fs[i][0], 0], [fs[i][0] + 0.2, 92], [fs[i][1] - 0.15, 92], [fs[i][1], 0]]);
        }
    });

    step("Altyazılar (" + D.caps.length + ")", function () {
        for (var i = 0; i < D.caps.length; i++) caption(comp, D.caps[i]);
    });

    step("Açılış defocus + kapanış logosu", function () {
        var a = adjLayer(comp, "Açılış defocus", 0, 0.36);
        var gi = gaussian(a, 24);
        keys(fxp(a, gi, 1), [[0, 24], [0.32, 0]]);
        var s = comp.layers.addSolid([0.01, 0.012, 0.03], "Kapanış karartma", 1080, 1920, 1, D.dur);
        span(s, 31.95, D.dur);
        keys(tr(s, "ADBE Opacity"), [[31.95, 0], [32.25, 100]]);
        var lg = comp.layers.add(imp(D.assets + "logo_full.png"));
        lg.name = "KAPANIŞ logo";
        span(lg, 32.02, D.dur);
        tr(lg, "ADBE Position").setValue([540, 930]);
        keys(tr(lg, "ADBE Scale"), [[32.02, [88, 88]], [D.dur, [100, 100]]], "lin");
        keys(tr(lg, "ADBE Opacity"), [[32.02, 0], [32.3, 100]]);
        fx(lg, "ADBE Glo2");
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try {
        proj.save(new File("/Users/yasaamedia/Desktop/Elyas/QuantRadaar/4-/PSD/QR4_AE.aep"));
        log("saved " + proj.file.fsName);
    } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
