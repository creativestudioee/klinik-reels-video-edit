// Builds the Gözlük edit as an editable comp. Data comes from `var D` (gen_ae.py).
(function () {
    var LOG = [];
    function log(s) { LOG.push(s); }
    function flush() {
        var f = new File("/tmp/ae_build_log.txt");
        f.encoding = "UTF-8";
        f.open("w");
        f.write(LOG.join("\n"));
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
    function fxp(L, i, n) {  // effect i (1-based), param n
        return L.property("ADBE Effect Parade").property(i).property(n);
    }
    function pct(p, v) { p.setValue(p.hasMax && p.maxValue > 100 ? v / 100 * p.maxValue : v); }
    function easeAll(p, idx, inf) {
        var dims = [1, 2, 3];
        for (var d = 0; d < dims.length; d++) {
            try {
                var a = [];
                for (var j = 0; j < dims[d]; j++) a.push(new KeyframeEase(0, inf));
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
                easeAll(p, k, 60);
            }
        }
    }
    function adjLayer(name, a, b) {
        var L = comp.layers.addSolid([1, 1, 1], name, 1080, 1920, 1, D.dur);
        L.adjustmentLayer = true;
        L.inPoint = a; L.outPoint = b;
        return L;
    }
    function dropShadow(L, op, dist, soft) {
        var e = fx(L, "ADBE Drop Shadow");
        var i = L.property("ADBE Effect Parade").numProperties;
        pct(fxp(L, i, 2), op);
        fxp(L, i, 4).setValue(dist);
        fxp(L, i, 5).setValue(soft);
    }
    function gradient(L, size) {  // green vertical gradient kept inside the glyphs
        fx(L, "ADBE Ramp");
        var i = L.property("ADBE Effect Parade").numProperties;
        fxp(L, i, 1).setValue([0, -0.67 * size]);
        fxp(L, i, 2).setValue(D.green[0]);
        fxp(L, i, 3).setValue([0, 0.13 * size]);
        fxp(L, i, 4).setValue(D.green[1]);
        fx(L, "ADBE Set Matte3");
        i = L.property("ADBE Effect Parade").numProperties;
        fxp(L, i, 1).setValue(L.index);
    }
    function textLayer(d, opts) {
        opts = opts || {};
        var L = comp.layers.addText(d.text);
        L.name = d.name;
        var tp = L.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tp.value;
        doc.resetCharStyle();
        doc.resetParagraphStyle();
        doc.font = FONT;
        doc.fontSize = d.size;
        doc.tracking = opts.tracking !== undefined ? opts.tracking : -30;
        doc.applyFill = opts.noFill ? false : true;
        doc.fillColor = [1, 1, 1];
        if (opts.stroke) {
            doc.applyStroke = true;
            doc.strokeColor = opts.stroke[0];
            doc.strokeWidth = opts.stroke[1];
            doc.strokeOverFill = true;
        } else {
            doc.applyStroke = false;
        }
        doc.justification = d.just == "l" ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY;
        tp.setValue(doc);
        tr(L, "ADBE Position").setValue([d.x, d.y]);
        if (d["in"] !== undefined) { L.inPoint = d["in"]; L.outPoint = d.out; }
        return L;
    }
    function wordBuild(L, d) {  // word-by-word: fade + blur->sharp + rise, keyed on the Index range start
        var anims = L.property("ADBE Text Properties").property("ADBE Text Animators");
        anims.addProperty("ADBE Text Animator");
        var an = anims.property(anims.numProperties);
        an.name = "Word build";
        var props = an.property("ADBE Text Animator Properties");
        props.addProperty("ADBE Text Opacity");
        props = anims.property(anims.numProperties).property("ADBE Text Animator Properties");
        props.property("ADBE Text Opacity").setValue(0);
        props.addProperty("ADBE Text Blur");
        props = anims.property(anims.numProperties).property("ADBE Text Animator Properties");
        props.property("ADBE Text Blur").setValue([d.size * 0.16, d.size * 0.16]);
        props.addProperty("ADBE Text Position 3D");
        props = anims.property(anims.numProperties).property("ADBE Text Animator Properties");
        props.property("ADBE Text Position 3D").setValue([0, d.size * 0.4, 0]);
        anims.property(anims.numProperties).property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        var sel = anims.property(anims.numProperties).property("ADBE Text Selectors").property(1);
        var adv = sel.property("ADBE Text Range Advanced");
        adv.property("ADBE Text Range Units").setValue(2);
        adv.property("ADBE Text Range Type2").setValue(3);
        sel = anims.property(anims.numProperties).property("ADBE Text Selectors").property(1);
        sel.property("ADBE Text Index End").setValue(d.times.length);
        var ks = [], last = -1;
        for (var i = 0; i < d.times.length; i++) {
            var t0 = Math.max(d.times[i], last + 0.01);
            var t1 = Math.max(t0 + 0.24, t0 + 0.01);
            ks.push([t0, i, "lin"]);
            ks.push([t1, i + 1, "lin"]);
            last = t1;
        }
        // overlapping words: keep keys monotonic in time
        for (i = 1; i < ks.length; i++) if (ks[i][0] <= ks[i - 1][0]) ks[i][0] = ks[i - 1][0] + 0.005;
        keys(sel.property("ADBE Text Index Start"), ks);
    }
    function caption(d) {
        var L = textLayer(d);
        wordBuild(L, d);
        if (d.grad) gradient(L, d.size);
        dropShadow(L, 55, 4, d.size * 0.3);
        if (!d.hold) keys(tr(L, "ADBE Opacity"), [[d.out - 0.12, 100], [d.out, 0]]);
        return L;
    }
    function shapeLayer(name, pos) {
        var L = comp.layers.addShape();
        L.name = name;
        tr(L, "ADBE Position").setValue(pos);
        return L;
    }
    function group(L) {
        var root = L.property("ADBE Root Vectors Group");
        root.addProperty("ADBE Vector Group");
        return root.numProperties;
    }
    function gv(L, gi) { return L.property("ADBE Root Vectors Group").property(gi).property("ADBE Vectors Group"); }
    function addRect(L, gi, size, pos, r) {
        gv(L, gi).addProperty("ADBE Vector Shape - Rect");
        var p = gv(L, gi).property(gv(L, gi).numProperties);
        p.property("ADBE Vector Rect Size").setValue(size);
        p.property("ADBE Vector Rect Position").setValue(pos);
        p.property("ADBE Vector Rect Roundness").setValue(r);
    }
    function addEllipse(L, gi, d) {
        gv(L, gi).addProperty("ADBE Vector Shape - Ellipse");
        gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Ellipse Size").setValue([d, d]);
        return gv(L, gi).property(gv(L, gi).numProperties);
    }
    function addPath(L, gi, pts) {
        gv(L, gi).addProperty("ADBE Vector Shape - Group");
        var s = new Shape();
        s.vertices = pts;
        s.closed = false;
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
    function step(name, f) {
        try { f(); log("ok  " + name); } catch (e) { log("ERR " + name + ": " + e.toString() + " (line " + e.line + ")"); }
    }

    // ---------- build ----------
    app.beginUndoGroup("Gözlük EDIT build");
    folder = proj.items.addFolder("Gözlük EDIT assets");
    comp = proj.items.addComp("Gözlük_EDIT", 1080, 1920, 1, D.dur, D.fps);
    comp.parentFolder = folder;
    var ham = imp(D.ham), hamL, AS = {};

    function hamTransform(L) {
        tr(L, "ADBE Anchor Point").setValue([1080, 0]);
        tr(L, "ADBE Position").setValue([540, 0]);
        var ks = [];
        for (var i = 0; i < D.hamScale.length; i++) ks.push([D.hamScale[i][0], [D.hamScale[i][1], D.hamScale[i][1]], D.hamScale[i][2]]);
        keys(tr(L, "ADBE Scale"), ks);
    }

    step("Ham + zoom per jump cut", function () {
        hamL = comp.layers.add(ham);
        hamL.name = "HAM (zoom her kesimde değişiyor)";
        hamTransform(hamL);
        fx(hamL, "ADBE Gaussian Blur 2");
        hamL.property("ADBE Effect Parade").property(1).name = "Netleşme (daha net)";
        var ks = [];
        for (var i = 0; i < D.rack.length; i++) ks.push([D.rack[i][0], D.rack[i][1]]);
        keys(fxp(hamL, 1, 1), ks);
        fxp(hamL, 1, 3).setValue(1);
        for (i = 0; i < D.cuts.length; i++) comp.markerProperty.setValueAtTime(D.cuts[i], new MarkerValue("jump cut"));
    });

    var W = D.wall, hookEnd = W.end;
    function wallKeysOpacity(L) { keys(tr(L, "ADBE Opacity"), [[0, 0], [0.5, 100, "ease"]]); }

    step("Hook background (blur + green tint)", function () {
        var a = adjLayer("HOOK arka plan blur", 0, hookEnd);
        fx(a, "ADBE Gaussian Blur 2");
        fxp(a, 1, 1).setValue(6);
        fxp(a, 1, 3).setValue(1);
        var s = comp.layers.addSolid([4 / 255, 26 / 255, 16 / 255], "HOOK yeşil ton", 1080, 1920, 1, D.dur);
        s.inPoint = 0; s.outPoint = hookEnd;
        tr(s, "ADBE Opacity").setValue(12);
    });

    function wallRow(target, r, i, opts) {
        var L = target.layers.addText(W.text);
        L.name = "NEDEN? satır " + (i + 1);
        var tp = L.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = tp.value;
        doc.resetCharStyle(); doc.resetParagraphStyle();
        doc.font = FONT; doc.fontSize = W.size; doc.tracking = 0;
        doc.justification = ParagraphJustification.LEFT_JUSTIFY;
        doc.applyFill = !opts.noFill; doc.fillColor = [1, 1, 1];
        if (opts.stroke) { doc.applyStroke = true; doc.strokeColor = opts.stroke[0]; doc.strokeWidth = opts.stroke[1]; doc.strokeOverFill = true; }
        else doc.applyStroke = false;
        tp.setValue(doc);
        keys(tr(L, "ADBE Position"), [[0, [r.x0, r.y]], [3.25, [r.x1, r.y]]]);
        L.inPoint = 0; L.outPoint = Math.min(hookEnd, target.duration);
        return L;
    }

    step("Hook NEDEN? outline rows", function () {
        for (var i = 0; i < W.rows.length; i++) if (!W.rows[i].glass) {
            var L = wallRow(comp, W.rows[i], i, { noFill: true, stroke: [D.deep, 6] });
            tr(L, "ADBE Opacity").setValue(50);
            keys(tr(L, "ADBE Opacity"), [[0, 0], [0.5, 50, "ease"]]);
        }
    });

    step("Hook NEDEN? glass rows", function () {
        var pre = proj.items.addComp("NEDEN glass rows", 1080, 1920, 1, 3.25, D.fps);
        pre.parentFolder = folder;
        var rim = proj.items.addComp("NEDEN glass rim", 1080, 1920, 1, 3.25, D.fps);
        rim.parentFolder = folder;
        var saved = comp;
        for (var i = 0; i < W.rows.length; i++) if (W.rows[i].glass) {
            wallRow(pre, W.rows[i], i, {});
            wallRow(rim, W.rows[i], i, { noFill: true, stroke: [[1, 1, 1], 4] });
        }
        comp = saved;
        var matte = comp.layers.add(pre);
        matte.name = "NEDEN glass matte";
        matte.outPoint = hookEnd;
        matte.enabled = false;
        wallKeysOpacity(matte);
        var frost = adjLayer("HOOK glass frost (NEDEN? içi)", 0, hookEnd);
        fx(frost, "ADBE Gaussian Blur 2");
        fxp(frost, 1, 1).setValue(22);
        fxp(frost, 1, 3).setValue(1);
        fx(frost, "ADBE Brightness & Contrast 2");
        fxp(frost, 2, 1).setValue(60);
        frost.setTrackMatte(matte, TrackMatteType.ALPHA);
        var haze = comp.layers.add(pre);
        haze.name = "NEDEN glass haze";
        haze.outPoint = hookEnd;
        keys(tr(haze, "ADBE Opacity"), [[0, 0], [0.5, 22, "ease"]]);
        var rl = comp.layers.add(rim);
        rl.name = "NEDEN glass rim";
        rl.outPoint = hookEnd;
        keys(tr(rl, "ADBE Opacity"), [[0, 0], [0.5, 85, "ease"]]);
    });

    step("Hook speaker cut-out (luma matte)", function () {
        var m = comp.layers.add(imp(D.assets + "hook_mask.mp4"));
        m.name = "HOOK maske";
        hamTransform(m);
        m.inPoint = 0; m.outPoint = hookEnd;
        m.enabled = false;
        var s = comp.layers.add(ham);
        s.name = "HOOK konuşmacı (maskeli)";
        hamTransform(s);
        s.inPoint = 0; s.outPoint = hookEnd;
        s.audioEnabled = false;
        s.setTrackMatte(m, TrackMatteType.LUMA);
    });

    function magnifier(M) {
        var a = adjLayer(M.name, M["in"], M.out);
        fx(a, "ADBE Magnify");
        var names = [];
        for (var i = 1; i <= a.property("ADBE Effect Parade").property(1).numProperties; i++)
            names.push(i + "=" + a.property("ADBE Effect Parade").property(1).property(i).name);
        log("    magnify params: " + names.join(", "));
        var c = [], sz = [], mg = [], op = [], ring = [], rop = [], lab = [];
        for (i = 0; i < M.keys.length; i++) {
            var k = M.keys[i];
            c.push([k.t, k.c]); sz.push([k.t, k.rr]); mg.push([k.t, k.m]); op.push([k.t, k.e * 100]);
            ring.push([k.t, [2 * k.rr + 14, 2 * k.rr + 14]]); rop.push([k.t, k.e * 86]);
            if (k.lab) lab.push([k.t, k.lab]);
        }
        keys(fxp(a, 1, 2), c);
        keys(fxp(a, 1, 3), mg);
        keys(fxp(a, 1, 5), sz);
        var R = shapeLayer(M.name + " halka", [0, 0]);
        R.inPoint = M["in"]; R.outPoint = M.out;
        var gi = group(R);
        var el = addEllipse(R, gi, 100);
        addStroke(R, gi, [1, 1, 1], 7, 100);
        keys(gv(R, gi).property(1).property("ADBE Vector Ellipse Size"), ring);
        keys(tr(R, "ADBE Position"), c);
        keys(tr(R, "ADBE Opacity"), rop);
        dropShadow(R, 60, 10, 50);
        if (M.label) {
            var L = textLayer({ name: "Büyütme sayacı", text: "1.0x", size: 64, x: lab[0][1][0], y: lab[0][1][1], just: "l",
                                "in": M["in"], out: M.out });
            keys(tr(L, "ADBE Position"), lab);
            keys(tr(L, "ADBE Opacity"), op);
            L.property("ADBE Text Properties").property("ADBE Text Document").expression =
                "var p = Math.min(1, Math.max(0, (time - " + M.a + ") / 0.9)); p = 1 - Math.pow(1 - p, 3); (1 + 2.5 * p).toFixed(1) + 'x'";
            gradient(L, 64);
            dropShadow(L, 55, 4, 20);
        }
    }

    for (var mi = 0; mi < D.mags.length; mi++) if (D.mags[mi].below) step("Magnifier " + D.mags[mi].name, function () { magnifier(D.mags[mi]); });

    step("B-roll (DJI, stabilized + graded)", function () {
        for (var i = 0; i < D.broll.length; i++) {
            var b = D.broll[i];
            var L = comp.layers.add(imp(D.assets + b.file));
            L.name = "B-ROLL " + b.file;
            L.stretch = b.stretch;
            L.startTime = b.start;
            L.inPoint = b["in"]; L.outPoint = b.out;
            tr(L, "ADBE Anchor Point").setValue([648, 0]);
            var pk = [], sk = [];
            for (var j = 0; j < b.keys.length; j++) { pk.push([b.keys[j][0], b.keys[j][1]]); sk.push([b.keys[j][0], [b.keys[j][2], b.keys[j][2]]]); }
            keys(tr(L, "ADBE Position"), pk);
            keys(tr(L, "ADBE Scale"), sk);
            keys(tr(L, "ADBE Opacity"), b.op);
        }
    });

    for (mi = 0; mi < D.mags.length; mi++) if (!D.mags[mi].below) step("Magnifier " + D.mags[mi].name, function () { magnifier(D.mags[mi]); });

    step("Glass panels", function () {
        for (var i = 0; i < D.panels.length; i++) {
            var P = D.panels[i], bx = P.box;
            var w = bx[2] - bx[0], h = bx[3] - bx[1], cx = (bx[0] + bx[2]) / 2 - 540, cy = (bx[1] + bx[3]) / 2 - 960;
            var pos = [], op = [];
            for (var j = 0; j < P.keys.length; j++) { pos.push([P.keys[j][0], [540, 960 + P.keys[j][1]]]); op.push([P.keys[j][0], P.keys[j][2]]); }
            var matte = shapeLayer(P.name + " matte", [540, 960]);
            var gi = group(matte);
            addRect(matte, gi, [w, h], [cx, cy], 46);
            addFill(matte, gi, [1, 1, 1], 100);
            keys(tr(matte, "ADBE Position"), pos);
            keys(tr(matte, "ADBE Opacity"), op);
            matte.inPoint = P["in"]; matte.outPoint = P.out;
            matte.enabled = false;
            var blur = adjLayer(P.name + " blur", P["in"], P.out);
            fx(blur, "ADBE Box Blur2");
            fxp(blur, 1, 1).setValue(26);
            fxp(blur, 1, 2).setValue(3);
            try { fxp(blur, 1, 4).setValue(1); } catch (e) {}
            blur.setTrackMatte(matte, TrackMatteType.ALPHA);
            var S = shapeLayer(P.name, [540, 960]);
            gi = group(S);
            addRect(S, gi, [w, h], [cx, cy], 46);
            addFill(S, gi, D.glassCol, 50);
            addStroke(S, gi, [1, 1, 1], 2, 33);
            keys(tr(S, "ADBE Position"), pos);
            keys(tr(S, "ADBE Opacity"), op);
            S.inPoint = P["in"]; S.outPoint = P.out;
            dropShadow(S, 45, 10, 48);
        }
    });

    step("Check list rows", function () {
        var r = 36;
        for (var i = 0; i < D.rows.length; i++) {
            var R = D.rows[i];
            var L = shapeLayer("Check " + (i + 1) + " ikon", [175, R.cy]);
            L.inPoint = R.tin - 0.1; L.outPoint = D.clOut[0] + D.clOut[1];
            var g1 = group(L);
            addEllipse(L, g1, 72);
            addStroke(L, g1, [1, 1, 1], 4, 47);
            var g2 = group(L);
            addEllipse(L, g2, 72);
            addFill(L, g2, D.green[1], 100);
            var g3 = group(L);
            addPath(L, g3, [[-0.42 * r, 0.02 * r], [-0.1 * r, 0.34 * r], [0.46 * r, -0.32 * r]]);
            addStroke(L, g3, [1, 1, 1], 7, 100);
            gv(L, g3).addProperty("ADBE Vector Filter - Trim");
            var trim = gv(L, g3).property(gv(L, g3).numProperties).property("ADBE Vector Trim End");
            var sc = [], po = [], op = [], fs = [], fo = [], tk = [];
            for (var j = 0; j < R.keys.length; j++) {
                var k = R.keys[j];
                sc.push([k.t, [80 + 20 * k.er, 80 + 20 * k.er]]); po.push([k.t, [175, R.cy + (1 - k.er) * 30]]);
                op.push([k.t, k.er * 100]); fs.push([k.t, [k.fs, k.fs]]); fo.push([k.t, k.fo]); tk.push([k.t, k.tick]);
            }
            op.push([D.clOut[0], 100]); op.push([D.clOut[0] + D.clOut[1], 0]);
            keys(tr(L, "ADBE Scale"), sc);
            keys(tr(L, "ADBE Position"), po);
            keys(tr(L, "ADBE Opacity"), op);
            keys(gtr(L, g2, "ADBE Vector Scale"), fs);
            keys(gtr(L, g2, "ADBE Vector Group Opacity"), fo);
            keys(trim, tk);
            var T = caption(R.text);
            keys(tr(T, "ADBE Opacity"), [[D.clOut[0], 100], [D.clOut[0] + D.clOut[1], 0]]);
        }
    });

    step("Captions (" + D.caps.length + " lines)", function () {
        for (var i = 0; i < D.caps.length; i++) caption(D.caps[i]);
    });

    step("Opening defocus + end fade", function () {
        var a = adjLayer("Açılış defocus", 0, 0.34);
        fx(a, "ADBE Gaussian Blur 2");
        keys(fxp(a, 1, 1), [[0, 24], [0.3, 0, "ease"]]);
        fxp(a, 1, 3).setValue(1);
        var s = comp.layers.addSolid([0, 0, 0], "Son karartma", 1080, 1920, 1, D.dur);
        s.inPoint = 33.9; s.outPoint = D.dur;
        keys(tr(s, "ADBE Opacity"), [[33.95, 0], [34.45, 100]]);
    });

    step("Music + SFX", function () {
        var mus = comp.layers.add(imp(D.assets + D.music.file));
        mus.name = "MÜZİK (kapatırsan müziksiz versiyon)";
        mus.startTime = -D.music.offset;
        mus.inPoint = 0; mus.outPoint = D.dur;
        var lv = mus.property("ADBE Audio Group").property("ADBE Audio Levels"), db = D.music.db;
        keys(lv, [[0, [-60, -60]], [0.3, [db, db]], [D.dur - 0.8, [db, db]], [D.dur, [-60, -60]]]);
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

    step("Fonts check", function () {
        var L = comp.layer("CAP 01 L2");
        log("    font used: " + L.property("ADBE Text Properties").property("ADBE Text Document").value.font);
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try {
        proj.save(proj.file);
        log("saved " + proj.file.fsName);
    } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
