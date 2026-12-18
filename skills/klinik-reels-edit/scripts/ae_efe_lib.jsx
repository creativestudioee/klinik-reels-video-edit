// Builds the Efe Hoca / Klinik Acibadem info video as an editable comp. Data comes from `var D` (gen_ae.py).
(function () {
    var LOG = [];
    function log(s) { LOG.push(s); }
    function flush() {
        var f = new File(D.log);
        f.open("w");
        f.write(LOG.join("\n") + "\n");
        f.close();
    }
    var FONT = "ProximaNova-Bold";
    var proj = app.project, comp, folder;

    // ---------- helpers ----------
    function imp(path) {
        var it = proj.importFile(new ImportOptions(new File(path)));
        it.parentFolder = folder;
        return it;
    }
    function tr(L, m) { return L.property("ADBE Transform Group").property(m); }
    function fx(L, match) { return L.property("ADBE Effect Parade").addProperty(match); }
    function fxp(L, i, n) { return L.property("ADBE Effect Parade").property(i).property(n); }
    function nfx(L) { return L.property("ADBE Effect Parade").numProperties; }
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
    // keys: [[t, v, mode]]; mode "lin" | "ease" | "hold"
    function keys(p, ks, defMode) {
        var ts = [], vs = [];
        for (var i = 0; i < ks.length; i++) { ts.push(ks[i][0]); vs.push(ks[i][1]); }
        p.setValuesAtTimes(ts, vs);
        for (i = 0; i < ks.length; i++) {
            var mode = ks[i][2] || defMode || "lin";
            var k = p.nearestKeyIndex(ks[i][0]);
            if (mode == "hold") {
                p.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.HOLD);
            } else if (mode == "ease") {
                p.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
                easeAll(p, k, 70);
            }
        }
    }
    function span(L, a, b) { L.inPoint = a; L.outPoint = b; }
    function adjLayer(name, a, b) {
        var L = comp.layers.addSolid([1, 1, 1], name, 1080, 1920, 1, D.dur);
        L.adjustmentLayer = true;
        span(L, a, b);
        return L;
    }
    function shadow(L, size) {
        fx(L, "ADBE Drop Shadow");
        var i = nfx(L);
        pct(fxp(L, i, 2), 60);
        fxp(L, i, 4).setValue(Math.max(3, size * 0.04));
        fxp(L, i, 5).setValue(size * 0.32);
    }
    function gradient(L, size) {  // green vertical gradient kept inside the glyphs
        fx(L, "ADBE Ramp");
        var i = nfx(L);
        fxp(L, i, 1).setValue([0, -0.7 * size]);
        fxp(L, i, 2).setValue(D.green[0]);
        fxp(L, i, 3).setValue([0, 0.1 * size]);
        fxp(L, i, 4).setValue(D.green[1]);
        fx(L, "ADBE Set Matte3");
        fxp(L, nfx(L), 1).setValue(L.index);
    }
    var nameCount = 0;
    function textLayer(text, size, x, y, opts) {
        opts = opts || {};
        var L = comp.layers.addText(text);
        nameCount++;
        L.name = (opts.prefix || "TXT") + " " + (nameCount < 10 ? "0" : "") + nameCount + " " + text;
        var tp = L.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tp.value;
        doc.resetCharStyle();
        doc.resetParagraphStyle();
        doc.font = FONT;
        doc.fontSize = size;
        doc.tracking = opts.tracking !== undefined ? opts.tracking : -30;
        doc.applyFill = true;
        doc.fillColor = opts.col || [1, 1, 1];
        doc.applyStroke = false;
        doc.justification = opts.just == "l" ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY;
        tp.setValue(doc);
        tr(L, "ADBE Position").setValue([x, y]);
        return L;
    }
    function wordBuild(L, size, times) {  // word-by-word: fade + blur->sharp + rise, keyed on the Index range start
        var anims = L.property("ADBE Text Properties").property("ADBE Text Animators");
        anims.addProperty("ADBE Text Animator");
        var an = anims.property(anims.numProperties);
        an.name = "Kelime kelime";
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Opacity").setValue(0);
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Blur");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Blur").setValue([size * 0.18, size * 0.18]);
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Position 3D");
        an = anims.property(anims.numProperties);
        an.property("ADBE Text Animator Properties").property("ADBE Text Position 3D").setValue([0, size * 0.42, 0]);
        an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        an = anims.property(anims.numProperties);
        var sel = an.property("ADBE Text Selectors").property(1);
        var adv = sel.property("ADBE Text Range Advanced");
        adv.property("ADBE Text Range Units").setValue(2);
        adv.property("ADBE Text Range Type2").setValue(3);
        an = anims.property(anims.numProperties);
        sel = an.property("ADBE Text Selectors").property(1);
        sel.property("ADBE Text Index End").setValue(times.length);
        var ks = [], last = -1;
        for (var i = 0; i < times.length; i++) {
            var t0 = Math.max(times[i], last + 0.01);
            var t1 = t0 + 0.24;
            ks.push([t0, i]);
            ks.push([t1, i + 1]);
            last = t1;
        }
        for (i = 1; i < ks.length; i++) if (ks[i][0] <= ks[i - 1][0]) ks[i][0] = ks[i - 1][0] + 0.005;
        keys(sel.property("ADBE Text Index Start"), ks);
    }
    function blurIn(L, t, amt, d) {
        fx(L, "ADBE Gaussian Blur 2");
        keys(fxp(L, nfx(L), 1), [[t, amt], [t + d, 0, "ease"]]);
    }
    function softOut(L, b) { if (b < D.dur - 0.01) keys(tr(L, "ADBE Opacity"), [[b - 0.1, 100], [b, 0]]); }
    function lineLayer(ln, a, b, opts) {
        opts = opts || {};
        opts.just = ln.just;
        var L = textLayer(ln.text, ln.size, ln.x, ln.y, opts);
        span(L, a, b);
        if (ln.times) wordBuild(L, ln.size, ln.times);
        if (ln.grad) gradient(L, ln.size);
        shadow(L, ln.size);
        return L;
    }
    function shapeLayer(name, pos) {
        var L = comp.layers.addShape();
        L.name = name;
        tr(L, "ADBE Position").setValue(pos);
        return L;
    }
    function group(L, name) {
        var root = L.property("ADBE Root Vectors Group");
        root.addProperty("ADBE Vector Group");
        if (name) root.property(root.numProperties).name = name;
        return root.numProperties;
    }
    function gv(L, gi) { return L.property("ADBE Root Vectors Group").property(gi).property("ADBE Vectors Group"); }
    function gtr(L, gi, m) { return L.property("ADBE Root Vectors Group").property(gi).property("ADBE Vector Transform Group").property(m); }
    function addRect(L, gi, size, pos, r) {
        gv(L, gi).addProperty("ADBE Vector Shape - Rect");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Rect Size").setValue(size);
        p.property("ADBE Vector Rect Position").setValue(pos);
        p.property("ADBE Vector Rect Roundness").setValue(r);
    }
    function addEllipse(L, gi, d, pos) {
        gv(L, gi).addProperty("ADBE Vector Shape - Ellipse");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Ellipse Size").setValue([d, d]);
        if (pos) p.property("ADBE Vector Ellipse Position").setValue(pos);
    }
    function addPath(L, gi, pts, closed) {
        gv(L, gi).addProperty("ADBE Vector Shape - Group");
        var s = new Shape();
        s.vertices = pts;
        s.closed = !!closed;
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
    function addTrim(L, gi, ks) {
        gv(L, gi).addProperty("ADBE Vector Filter - Trim");
        keys(gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Trim End"), ks);
    }
    function step(name, f) {
        try { f(); log("ok  " + name); } catch (e) { log("ERR " + name + ": " + e.toString() + " (line " + e.line + ")"); }
    }
    function q(s) { return '"' + s.replace(/"/g, '\\"') + '"'; }
    // frosted glass panel: blurred backdrop through a rounded matte + dark green tint + thin white rim
    function glass(name, bx, a, b, radius, slide) {
        var w = bx[2] - bx[0], h = bx[3] - bx[1], cx = (bx[0] + bx[2]) / 2 - 540, cy = (bx[1] + bx[3]) / 2 - 960;
        var pos = slide ? [[a, [540 + slide[0], 960 + slide[1]]], [a + 0.26, [540, 960], "ease"]] : [[a, [540, 960]]];
        var op = [[a, 0], [a + 0.2, 100]];
        if (b < D.dur - 0.01) op = op.concat([[b - 0.1, 100], [b, 0]]);
        var M = shapeLayer(name + " matte", [540, 960]);
        var gi = group(M);
        addRect(M, gi, [w, h], [cx, cy], radius);
        addFill(M, gi, [1, 1, 1], 100);
        keys(tr(M, "ADBE Position"), pos);
        keys(tr(M, "ADBE Opacity"), op);
        span(M, a, b);
        M.enabled = false;
        var Bl = adjLayer(name + " blur", a, b);
        fx(Bl, "ADBE Box Blur2");
        fxp(Bl, 1, 1).setValue(28);
        fxp(Bl, 1, 2).setValue(3);
        try { fxp(Bl, 1, 4).setValue(1); } catch (e) {}
        Bl.setTrackMatte(M, TrackMatteType.ALPHA);
        var S = shapeLayer(name, [540, 960]);
        gi = group(S);
        addRect(S, gi, [w, h], [cx, cy], radius);
        addFill(S, gi, [0.02, 0.16, 0.08], 45);
        addStroke(S, gi, [1, 1, 1], 2, 35);
        keys(tr(S, "ADBE Position"), pos);
        keys(tr(S, "ADBE Opacity"), op);
        span(S, a, b);
        shadow(S, 140);
        return S;
    }
    function fadeWith(L, a, b) {
        var op = [[a, 0], [a + 0.2, 100]];
        if (b < D.dur - 0.01) op = op.concat([[b - 0.1, 100], [b, 0]]);
        keys(tr(L, "ADBE Opacity"), op);
    }

    // ---------- styles ----------
    var STY = {};
    STY.behind = function (it) {  // cover-story masthead placed behind the cut-out speaker
        var l1 = lineLayer(it.lines[0], it["in"], it.out, { prefix: "HOOK ARKA", tracking: 300 });
        keys(tr(l1, "ADBE Opacity"), [[0.15, 0], [0.45, 90, "ease"]]);
        var l2 = lineLayer(it.lines[1], it["in"], it.out, { prefix: "HOOK ARKA", tracking: -20 });
        keys(tr(l2, "ADBE Scale"), [[0, [114, 114]], [0.8, [100, 100], "ease"], [2.4, [97, 97]]]);
        keys(tr(l2, "ADBE Opacity"), [[0, 0], [0.25, 100]]);
        blurIn(l2, 0, 30, 0.35);
    };
    STY.border = function (it) {  // magazine inset border in front of the speaker
        var S = shapeLayer("HOOK cerceve", [540, 960]);
        var gi = group(S);
        addRect(S, gi, [1000, 1840], [0, 0], 34);
        addStroke(S, gi, [1, 1, 1], 4, 70);
        addTrim(S, gi, [[0.05, 0], [0.75, 100, "ease"]]);
        span(S, it["in"], it.out);
        softOut(S, it.out);
    };
    STY.build = function (it) {
        for (var i = 0; i < it.lines.length; i++) softOut(lineLayer(it.lines[i], it["in"], it.out, { prefix: "YAZI" }), it.out);
    };
    STY.punch = function (it) {  // static punch: hard in, tiny blur, slow scale drift
        for (var i = 0; i < it.lines.length; i++) {
            var a = it["in"] + (it.lag ? it.lag[i] : 0);
            var L = lineLayer(it.lines[i], a, it.out, { prefix: "PUNCH" });
            if (!it.lines[i].times) {
                blurIn(L, a, 14, 0.12);
                keys(tr(L, "ADBE Scale"), [[a, [100, 100]], [it.out, [104, 104]]]);
            }
            softOut(L, it.out);
        }
    };
    STY.swap = function (it) {  // one word at a time, hard swap
        for (var i = 0; i < it.words.length; i++) {
            var w = it.words[i];
            var L = lineLayer({ text: w.text, size: w.size, x: 540, y: it.y, grad: w.grad }, w["in"], w.out, { prefix: "SWAP" });
            blurIn(L, w["in"], 10, 0.1);
            keys(tr(L, "ADBE Scale"), [[w["in"], [94, 94]], [w["in"] + 0.14, [100, 100], "ease"]]);
        }
    };
    STY.box = function (it) {  // solid rounded box wipes in left->right, text sits on it
        var name = "KUTU YAZI " + it.text;
        var B = shapeLayer("KUTU " + it.text, [540, it.y]);
        span(B, it["in"], it.out);
        var gi = group(B);
        addRect(B, gi, [100, 100], [0, 0], 22);
        addFill(B, gi, it.box, 100);
        var R = gv(B, gi).property(1);
        var ex = "var L=thisComp.layer(" + q(name) + ");var r=L.sourceRectAtTime(L.inPoint+0.3,false);";
        R.property("ADBE Vector Rect Size").expression = ex + "[r.width+70,r.height+38]";
        R.property("ADBE Vector Rect Position").expression = ex + "[r.left+r.width/2,r.top+r.height/2]";
        shadow(B, it.size);
        fx(B, "ADBE Linear Wipe");
        var i = nfx(B);
        fxp(B, i, 2).setValue(270);
        keys(fxp(B, i, 1), [[it["in"], 100], [it["in"] + 0.26, 0, "ease"]]);
        softOut(B, it.out);
        var T = textLayer(it.text, it.size, 540, it.y, { col: it.col, tracking: -20 });
        T.name = name;
        span(T, it["in"], it.out);
        keys(tr(T, "ADBE Opacity"), [[it["in"] + 0.08, 0], [it["in"] + 0.24, 100], [it.out - 0.1, 100], [it.out, 0]]);
        keys(tr(T, "ADBE Position"), [[it["in"] + 0.08, [512, it.y]], [it["in"] + 0.3, [540, it.y], "ease"]]);
    };
    STY.nametag = function (it) {  // glass pill lower third slides in from the left
        var h = 128, w = it.w, x0 = 60, a = it["in"], b = it.out;
        var bx = [x0, it.y - h / 2, x0 + w, it.y + h / 2];
        glass("ISIM pill", bx, a, b, h / 2, [-80, 0]);
        var dot = shapeLayer("ISIM nokta", [x0 + 60, it.y]);
        var gi = group(dot);
        addEllipse(dot, gi, 22);
        addFill(dot, gi, D.green[0], 100);
        span(dot, a, b);
        keys(tr(dot, "ADBE Scale"), [[a + 0.25, [0, 0]], [a + 0.45, [100, 100], "ease"]]);
        softOut(dot, b);
        var n = textLayer(it.name, 46, x0 + 95, it.y - 2, { just: "l", tracking: -10, prefix: "ISIM" });
        span(n, a, b);
        keys(tr(n, "ADBE Position"), [[a + 0.1, [x0 + 55, it.y - 2]], [a + 0.38, [x0 + 95, it.y - 2], "ease"]]);
        fadeWith(n, a + 0.1, b);
        var s = textLayer(it.sub, 32, x0 + 95, it.y + 38, { just: "l", tracking: 0, col: D.green[0], prefix: "ISIM" });
        span(s, a, b);
        keys(tr(s, "ADBE Position"), [[a + 0.16, [x0 + 55, it.y + 38]], [a + 0.44, [x0 + 95, it.y + 38], "ease"]]);
        fadeWith(s, a + 0.16, b);
    };
    STY.icard = function (it) {  // glass info card with a drawn medical cross icon
        var a = it["in"], b = it.out;
        glass("BILGI kart", it.box, a, b, 44, [0, 70]);
        var cy = (it.box[1] + it.box[3]) / 2;
        var I = shapeLayer("BILGI ikon", [195, cy]);
        var g2 = group(I, "Arti");
        addRect(I, g2, [26, 72], [0, 0], 6);
        addRect(I, g2, [72, 26], [0, 0], 6);
        addFill(I, g2, [1, 1, 1], 100);
        var g1 = group(I, "Daire");
        addEllipse(I, g1, 132);
        addFill(I, g1, D.brand, 100);
        span(I, a, b);
        keys(tr(I, "ADBE Scale"), [[a + 0.15, [0, 0]], [a + 0.45, [100, 100], "ease"]]);
        keys(tr(I, "ADBE Rotate Z"), [[a + 0.15, -90], [a + 0.5, 0, "ease"]]);
        shadow(I, 80);
        softOut(I, b);
        for (var i = 0; i < it.lines.length; i++) softOut(lineLayer(it.lines[i], a, b, { prefix: "BILGI" }), b);
    };
    STY.checklist = function (it) {  // glass panel, rows tick in on their spoken words
        var a = it["in"], b = it.out;
        glass("LISTE panel", it.box, a, b, 44, [0, 80]);
        var H = lineLayer(it.header, a, b, { prefix: "LISTE", tracking: 260 });
        keys(tr(H, "ADBE Opacity"), [[a + 0.15, 0], [a + 0.4, 80]]);
        softOut(H, b);
        var r = 36;
        for (var i = 0; i < it.rows.length; i++) {
            var R = it.rows[i], t = R.t, iy = R.y - 20;
            var L = shapeLayer("LISTE ikon " + (i + 1), [195, iy]);
            span(L, t - 0.1, b);
            var g3 = group(L, "Tik");
            addPath(L, g3, [[-0.42 * r, 0.02 * r], [-0.1 * r, 0.34 * r], [0.46 * r, -0.32 * r]]);
            addStroke(L, g3, [1, 1, 1], 7, 100);
            addTrim(L, g3, [[t + 0.1, 0], [t + 0.36, 100, "ease"]]);
            var g2 = group(L, "Dolgu");
            addEllipse(L, g2, 72);
            addFill(L, g2, D.brand, 100);
            var g1 = group(L, "Halka");
            addEllipse(L, g1, 72);
            addStroke(L, g1, [1, 1, 1], 4, 50);
            keys(gtr(L, g2, "ADBE Vector Scale"), [[t, [0, 0]], [t + 0.22, [100, 100], "ease"]]);
            keys(tr(L, "ADBE Opacity"), [[t - 0.1, 0], [t + 0.05, 100]]);
            softOut(L, b);
            var times = [], nw = R.text.split(" ").length;
            for (var k = 0; k < nw; k++) times.push(t + 0.07 * k);
            softOut(lineLayer({ text: R.text, size: 56, x: 265, y: R.y, just: "l", times: times }, t - 0.05, b, { prefix: "LISTE" }), b);
        }
    };
    STY.chart = function (it) {  // glass panel with a growing success line chart
        var a = it["in"], b = it.out, g0 = it.grow[0], g1 = it.grow[1];
        glass("GRAFIK panel", it.box, a, b, 44, [0, 80]);
        var G = shapeLayer("GRAFIK", [540, it.chartY]);
        span(G, a, b);
        var gg = group(G, "Izgara");
        for (var k = -1; k <= 1; k++) addPath(G, gg, [[-360, k * 110], [360, k * 110]]);
        addStroke(G, gg, [1, 1, 1], 2, 16);
        var ga = group(G, "Cizgi");
        addPath(G, ga, it.pts);
        addStroke(G, ga, D.green[0], 12, 100);
        addTrim(G, ga, [[g0, 0], [g1, 100, "ease"]]);
        var gd = group(G, "Nokta");
        addEllipse(G, gd, 56);
        addFill(G, gd, D.green[0], 35);
        addEllipse(G, gd, 26);
        addFill(G, gd, [1, 1, 1], 100);
        gtr(G, gd, "ADBE Vector Position").expression =
            "var g=content(\"Cizgi\");g.content(1).path.pointOnPath(g.content(3).end/100)";
        keys(gtr(G, gd, "ADBE Vector Group Opacity"), [[g0, 0], [g0 + 0.1, 100]]);
        fadeWith(G, a + 0.1, b);
        fx(G, "ADBE Glo2");
        try { fxp(G, nfx(G), 3).setValue(30); } catch (e) {}
        var lab = lineLayer(it.label, a, b, { prefix: "GRAFIK", tracking: 260 });
        fadeWith(lab, a + 0.2, b);
        for (var i = 0; i < it.lines.length; i++) softOut(lineLayer(it.lines[i], a, b, { prefix: "GRAFIK" }), b);
    };

    // ---------- build ----------
    app.beginUndoGroup("Efe EDIT build");
    var old = [];
    for (var k = 1; k <= proj.numItems; k++) {
        var o = proj.item(k);
        if (o.name == D.comp || o.name == D.comp + " assets") old.push(o);
    }
    for (k = 0; k < old.length; k++) { try { old[k].remove(); } catch (e) {} }
    folder = proj.items.addFolder(D.comp + " assets");
    comp = proj.items.addComp(D.comp, 1080, 1920, 1, D.dur, D.fps);
    var ham = imp(D.ham);

    function hamTransform(L) {
        tr(L, "ADBE Anchor Point").setValue(D.anchor);
        keys(tr(L, "ADBE Position"), D.hamPos);
        keys(tr(L, "ADBE Scale"), D.hamScale);
    }

    step("Ham + zoom", function () {
        var L = comp.layers.add(ham);
        L.name = "HAM (zoom her cumlede degisiyor)";
        hamTransform(L);
    });

    step("Hook background", function () {
        var a = adjLayer("HOOK arka plan blur", 0, 2.4);
        fx(a, "ADBE Gaussian Blur 2");
        fxp(a, 1, 1).setValue(45);
        fxp(a, 1, 3).setValue(1);
        fx(a, "ADBE Brightness & Contrast 2");
        fxp(a, 2, 1).setValue(-30);
        var s = comp.layers.addSolid([0.02, 0.14, 0.07], "HOOK yesil ton", 1080, 1920, 1, D.dur);
        span(s, 0, 2.4);
        tr(s, "ADBE Opacity").setValue(28);
        keys(tr(s, "ADBE Opacity"), [[2.0, 28], [2.4, 0]]);
        keys(fxp(a, 1, 1), [[2.0, 45], [2.4, 0, "ease"]]);
    });

    var ii;
    for (ii = 0; ii < D.items.length; ii++) if (D.items[ii].type == "behind")
        step("Hook title", function () { STY.behind(D.items[ii]); });

    step("Hook speaker cut-out", function () {
        var m = comp.layers.add(imp(D.assets + "hook_mask.mp4"));
        m.name = "HOOK maske";
        hamTransform(m);
        span(m, 0, 2.44);
        m.enabled = false;
        var s = comp.layers.add(ham);
        s.name = "HOOK konusmaci (maskeli)";
        hamTransform(s);
        span(s, 0, 2.44);
        s.audioEnabled = false;
        s.setTrackMatte(m, TrackMatteType.LUMA);
    });

    for (ii = 0; ii < D.items.length; ii++) if (D.items[ii].type != "behind")
        step("Item " + ii + " " + D.items[ii].type, function () { STY[D.items[ii].type](D.items[ii]); });

    step("Opening defocus", function () {
        var a = adjLayer("Acilis defocus", 0, 0.34);
        fx(a, "ADBE Gaussian Blur 2");
        keys(fxp(a, 1, 1), [[0, 26], [0.32, 0, "ease"]]);
        fxp(a, 1, 3).setValue(1);
    });

    step("Music + SFX", function () {
        var mus = comp.layers.add(imp(D.assets + D.music.file));
        mus.name = "MUZIK (kapatirsan muziksiz)";
        mus.startTime = -D.music.offset;
        span(mus, 0, D.dur);
        var lv = mus.property("ADBE Audio Group").property("ADBE Audio Levels"), db = D.music.db;
        keys(lv, [[0, [-40, -40]], [0.3, [db, db]], [D.dur - 0.8, [db, db]], [D.dur, [-60, -60]]]);
        mus.moveToEnd();
        var cache = {};
        for (var i = 0; i < D.sfx.length; i++) {
            var f = D.sfx[i][0];
            if (!cache[f]) cache[f] = imp(D.assets + f);
            var L = comp.layers.add(cache[f]);
            L.name = "SFX " + f.replace(".mp3", "");
            L.startTime = Math.max(0, D.sfx[i][1]);
            L.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([D.sfx[i][2], D.sfx[i][2]]);
            L.moveToEnd();
        }
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try { proj.save(new File(D.save)); log("saved " + proj.file.fsName); } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
