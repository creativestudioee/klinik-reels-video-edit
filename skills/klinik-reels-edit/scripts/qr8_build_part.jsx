    // ---------- build (data-driven, QR video 5+) ----------
    app.beginUndoGroup(D.compName + " build");
    var old = find(D.compName); if (old) old.remove();
    var oldF = find(D.compName + " assets"); if (oldF) oldF.remove();
    if (!find("Smartphone_03")) {
        var ref = proj.importFile(new ImportOptions(new File(D.phoneAep)));
        ref.name = "_REF_Phone3D";
    }
    folder = proj.items.addFolder(D.compName + " assets");
    comp = proj.items.addComp(D.compName, 1080, 1920, 1, D.dur, D.fps);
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
    function topTint(name, a, b, op) {
        var s = comp.layers.addSolid(D.navy, name, 1080, 1920, 1, D.dur);
        span(s, a, b);
        maskRect(s, -50, -50, 1130, 820, 260);
        keys(tr(s, "ADBE Opacity"), [[a, 0], [a + 0.25, op], [b - 0.08, op], [b, 0]]);
        return s;
    }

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

    step("HAM + subtle zoom per scene", function () {
        var h = comp.layers.add(ham);
        h.name = "HAM (her sahnede hafif zoom)";
        h.audioEnabled = false;
        hamTransform(h);
    });

    for (var wi = 0; wi < D.walls.length; wi++) step("Yazı duvarı " + D.walls[wi].label, function () {
        var W = D.walls[wi];
        topTint(W.label + " arka plan koyulaştırma", W.a, W.b, 62);
        for (var i = 0; i < W.rows.length; i++) {
            var r = W.rows[i];
            var L = textLayer(comp, { name: W.label + " duvar satır " + (i + 1), text: r[4], size: W.size, x: 0, y: r[0], just: "l" },
                              r[3] ? { tracking: -10 } : { tracking: -10, noFill: true, stroke: [[1, 1, 1], 4] });
            span(L, W.a, W.b);
            keys(tr(L, "ADBE Position"), [[W.a, [r[1], r[0]]], [W.b, [r[2], r[0]]]], "lin");
            var pk = r[3] ? 92 : 55;
            if (r[3]) gradient(L, W.size);
            keys(tr(L, "ADBE Opacity"), [[W.a, 0], [W.a + 0.3, pk], [W.b - 0.1, pk], [W.b, 0]]);
        }
    });

    for (var ci = 0; ci < D.covers.length; ci++) step("Kapak " + D.covers[ci].title, function () {
        var C = D.covers[ci], a = C.a, b = C.b;
        topTint("KAPAK arka plan koyulaştırma", a, b, 70);
        var t = textLayer(comp, { name: "KAPAK masthead " + C.title, text: C.title, size: C.size, x: 540, y: C.y }, { tracking: -15 });
        span(t, a, b);
        gradient(t, C.size);
        keys(tr(t, "ADBE Scale"), [[a, [112, 112]], [a + 0.5, [100, 100]], [b, [97, 97]]]);
        keys(tr(t, "ADBE Opacity"), [[a, 0], [a + 0.25, 100], [b - 0.08, 100], [b, 0]]);
        var s = textLayer(comp, { name: "KAPAK alt satır", text: C.sub, size: 28, x: 540, y: C.y + 60 }, { tracking: 60 });
        span(s, a, b);
        keys(tr(s, "ADBE Opacity"), [[a + 0.15, 0], [a + 0.4, 85], [b - 0.08, 85], [b, 0]]);
        var fr = shapeLayer(comp, "KAPAK ince çerçeve", [540, 960]);
        var gi = group(fr); addRect(fr, gi, [1000, 1840], [0, 0], 0); addStroke(fr, gi, [1, 1, 1], 2, 45);
        span(fr, a, b);
        keys(tr(fr, "ADBE Opacity"), [[a, 0], [a + 0.3, 100], [b - 0.08, 100], [b, 0]]);
    });

    step("Maskeli konuşmacı", function () {
        for (var i = 0; i < D.masks.length; i++) {
            var sg = D.masks[i];
            var m = comp.layers.add(imp(D.assets + sg[0]));
            m.name = sg[4] + " maske (Vision, yumuşatılmış)";
            m.startTime = sg[1];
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

    step("Marka arka planı (navy + mor/cyan ışık)", function () {
        var bgComp = proj.items.addComp("BG_QuantRadar " + D.compName, 1080, 1920, 1, D.dur, D.fps);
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

    function dupChain(n, label) {
        var scene = find("Smartphone_0" + n), pre = find("Smartphone_0" + n + "_PreComp"), ph = find("Placeholder_0" + n);
        var s2 = scene.duplicate(), p2 = pre.duplicate(), h2 = ph.duplicate();
        s2.name = D.tag + " " + label + " (sahne)"; p2.name = D.tag + " " + label + " (3D)"; h2.name = D.tag + " " + label + " EKRAN";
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
            tr(cl, "ADBE Position").setValue([621, 1324]);
        }
        var L = comp.layers.add(ch.scene);
        L.name = P.name;
        L.startTime = P.a - P.t0;
        span(L, P.a - 0.08, P.b + 0.08);
        tr(L, "ADBE Anchor Point").setValue(D.centers[P.scene]);
        keys(tr(L, "ADBE Position"), [[P.a - 0.08, [P.x, P.y + 90]], [P.a + 0.35, [P.x, P.y]], [P.b, [P.x, P.y - 20]]]);
        keys(tr(L, "ADBE Scale"), [[P.a - 0.08, [P.s * 0.9, P.s * 0.9]], [P.a + 0.35, [P.s, P.s]], [P.b, [P.s * 1.03, P.s * 1.03]]]);
        keys(tr(L, "ADBE Opacity"), [[P.a - 0.08, 0], [P.a + 0.14, 100], [P.b - 0.06, 100], [P.b + 0.08, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[P.a - 0.08, 26], [P.a + 0.28, 0], [P.b - 0.06, 0], [P.b + 0.08, 18]]);
        dropShadow(L, 60, 26, 90);
    });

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
            var ks = [];
            for (var i = 0; i < remap.length; i++) ks.push([remap[i][0], remap[i][1], "lin"]);
            keys(cl.property("ADBE Time Remapping"), ks, "lin");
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
    for (var fi = 0; fi < D.flats.length; fi++) step("Düz telefon " + D.flats[fi].name, function () {
        var F = D.flats[fi], a = F.a, b = F.b;
        var c = flatPhone(D.tag + " Düz Telefon · " + F.name, F.file, b - a + 0.3, F.remap);
        var L = comp.layers.add(c);
        L.name = "DÜZ TELEFON · " + F.name;
        L.startTime = a - 0.1; span(L, a - 0.1, b + 0.1);
        tr(L, "ADBE Anchor Point").setValue([540, 830]);
        var pk = [], sk = [];
        for (var i = 0; i < F.keys.length; i++) { pk.push([F.keys[i][0], F.keys[i][2]]); sk.push([F.keys[i][0], [F.keys[i][1], F.keys[i][1]]]); }
        keys(tr(L, "ADBE Position"), pk);
        keys(tr(L, "ADBE Scale"), sk);
        keys(tr(L, "ADBE Opacity"), [[a - 0.1, 0], [a + 0.1, 100], [b - 0.06, 100], [b + 0.1, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[a - 0.1, 30], [a + 0.4, 0]]);
        dropShadow(L, 60, 24, 90);
    });

    function card(file, name, a, b, pos, sc, rot) {
        var L = comp.layers.add(imp(D.assets + file));
        L.name = name;
        span(L, a, b);
        keys(tr(L, "ADBE Position"), [[a, [pos[0], pos[1] + 70]], [a + 0.3, pos], [b, [pos[0], pos[1] - 18]]]);
        keys(tr(L, "ADBE Scale"), [[a, [sc * 0.92, sc * 0.92]], [a + 0.3, [sc, sc]], [b, [sc * 1.02, sc * 1.02]]]);
        tr(L, "ADBE Rotate Z").setValue(rot);
        keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.12, 100], [b, 0]]);
        var gi = gaussian(L, 0);
        keys(fxp(L, gi, 1), [[a, 22], [a + 0.24, 0]]);
        dropShadow(L, 58, 18, 60);
    }
    step("UI kartları", function () {
        for (var i = 0; i < D.cards.length; i++) { var k = D.cards[i]; card(k[0], k[1], k[2], k[3], k[4], k[5], k[6]); }
    });

    for (var li = 0; li < D.logos.length; li++) step("QuantRadar AI logo anı " + D.logos[li].a, function () {
        var G = D.logos[li], a = G.a, b = G.b;
        var ic = comp.layers.add(imp(D.assets + "logo_icon.png"));
        ic.name = "LOGO ikon (QuantRadar AI dediği an)";
        span(ic, a, b);
        tr(ic, "ADBE Position").setValue([540, G.iconY]);
        keys(tr(ic, "ADBE Scale"), [[a, [G.iconS * 0.6, G.iconS * 0.6]], [a + 0.35, [G.iconS, G.iconS]], [b, [G.iconS * 1.06, G.iconS * 1.06]]]);
        keys(tr(ic, "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.1, 100], [b, 0]]);
        fx(ic, "ADBE Glo2");
        if (G.noText) return;
        var t = textLayer(comp, { name: "LOGO yazı QuantRadar AI", text: "QuantRadar AI", size: G.size, x: 540, y: G.textY }, { tracking: -20 });
        span(t, a + 0.08, b);
        wordBuild(t, { size: G.size, times: [a + 0.1, a + 0.45] });
        gradient(t, G.size);
        dropShadow(t, 65, 3, 26);
        keys(tr(t, "ADBE Opacity"), [[b - 0.1, 100], [b, 0]]);
    });

    function glassPanel(name, bx, a, b) {
        var w = bx[2] - bx[0], h = bx[3] - bx[1], cx = (bx[0] + bx[2]) / 2, cy = (bx[1] + bx[3]) / 2;
        var matte = shapeLayer(comp, name + " matte", [cx, cy]);
        var gi = group(matte); addRect(matte, gi, [w, h], [0, 0], 46); addFill(matte, gi, [1, 1, 1], 100);
        span(matte, a, b);
        var blur = adjLayer(comp, name + " buzlu cam", a, b);
        fx(blur, "ADBE Box Blur2"); fxp(blur, nfx(blur), 1).setValue(28); fxp(blur, nfx(blur), 2).setValue(3);
        try { fxp(blur, 1, 4).setValue(1); } catch (e) {}
        blur.setTrackMatte(matte, TrackMatteType.ALPHA);
        var S = shapeLayer(comp, name, [cx, cy]);
        gi = group(S); addRect(S, gi, [w, h], [0, 0], 46); addFill(S, gi, D.glassCol, 60); addStroke(S, gi, [1, 1, 1], 2, 30);
        span(S, a, b);
        dropShadow(S, 45, 10, 48);
        var lays = [matte, S];
        for (var i = 0; i < lays.length; i++) {
            keys(tr(lays[i], "ADBE Position"), [[a, [cx, cy + 80]], [a + 0.32, [cx, cy]], [b, [cx, cy - 10]]]);
            keys(tr(lays[i], "ADBE Opacity"), [[a, 0], [a + 0.2, 100], [b - 0.15, 100], [b, 0]]);
        }
    }

    if (D.checklist) step("Check list (veri aileleri)", function () {
        var C = D.checklist, bx = C.box, a = C.a, b = C.out;
        glassPanel("CHECK panel", bx, a, b);
        for (var i = 0; i < C.rows.length; i++) {
            var R = C.rows[i], ry = bx[1] + C.first + i * C.gap, t = R[1];
            var ic = shapeLayer(comp, "CHECK " + (i + 1) + " ikon", [190, ry - 18]);
            span(ic, a, b);
            var g1 = group(ic); addEllipse(ic, g1, 58); addStroke(ic, g1, [1, 1, 1], 3, 45);
            var g2 = group(ic); addEllipse(ic, g2, 58); addFill(ic, g2, D.cyan, 100);
            var g3 = group(ic); var r = 28;
            addPath(ic, g3, [[-0.42 * r, 0.02 * r], [-0.1 * r, 0.34 * r], [0.46 * r, -0.32 * r]], false);
            addStroke(ic, g3, [1, 1, 1], 6, 100);
            gv(ic, g3).addProperty("ADBE Vector Filter - Trim");
            keys(gv(ic, g3).property(gv(ic, g3).numProperties).property("ADBE Vector Trim End"), [[t + 0.08, 0], [t + 0.34, 100]]);
            keys(gtr(ic, g2, "ADBE Vector Scale"), [[t - 0.02, [0, 0]], [t + 0.22, [100, 100]]]);
            keys(tr(ic, "ADBE Opacity"), [[a + 0.1, 0], [a + 0.3, 100], [b - 0.15, 100], [b, 0]]);
            var T = textLayer(comp, { name: "CHECK " + (i + 1) + " " + R[0], text: R[0], size: 52, x: 250, y: ry, just: "l" }, { tracking: -15 });
            span(T, a, b);
            var wt = []; for (var q = 0; q < R[0].split(" ").length; q++) wt.push(t + q * 0.07);
            wordBuild(T, { size: 52, times: wt });
            keys(tr(T, "ADBE Opacity"), [[b - 0.15, 100], [b, 0]]);
            dropShadow(T, 50, 2, 12);
        }
    });

    if (D.chips) step("AL / SAT değil, NEDEN?", function () {
        var K = D.chips, a = K.a, b = K.b;
        glassPanel("AL-SAT panel", K.box, a, b);
        for (var i = 0; i < K.items.length; i++) {
            var it = K.items[i];
            var T = textLayer(comp, { name: "CHIP " + it[0], text: it[0], size: 120, x: it[2], y: K.y }, { tracking: -10, color: it[1] });
            span(T, it[3] - 0.02, K.bigT + 0.12);
            wordBuild(T, { size: 120, times: [it[3]] });
            keys(tr(T, "ADBE Opacity"), [[K.strikeT + 0.25, 100], [K.bigT + 0.12, 0]]);
            dropShadow(T, 55, 3, 24);
            var w = it[4];
            var S = shapeLayer(comp, "CHIP çizgi " + it[0], [it[2], K.y - 42]);
            var gi = group(S); addPath(S, gi, [[-w / 2, 0], [w / 2, 0]], false); addStroke(S, gi, [1, 1, 1], 10, 100);
            gv(S, gi).addProperty("ADBE Vector Filter - Trim");
            keys(gv(S, gi).property(gv(S, gi).numProperties).property("ADBE Vector Trim End"), [[K.strikeT + i * 0.06, 0], [K.strikeT + 0.22 + i * 0.06, 100]]);
            span(S, K.strikeT + i * 0.06 + 0.04, K.bigT + 0.12);
            keys(tr(S, "ADBE Opacity"), [[K.strikeT + 0.25, 100], [K.bigT + 0.12, 0]]);
        }
        var B = textLayer(comp, { name: "NEDEN?", text: K.big, size: 170, x: 540, y: K.y + 20 }, { tracking: -15 });
        span(B, K.bigT, b);
        gradient(B, 170);
        dropShadow(B, 60, 3, 40);
        keys(tr(B, "ADBE Scale"), [[K.bigT, [80, 80]], [K.bigT + 0.35, [100, 100]], [b, [104, 104]]]);
        keys(tr(B, "ADBE Opacity"), [[K.bigT, 0], [K.bigT + 0.15, 100], [b - 0.1, 100], [b, 0]]);
        gaussian(B, 0);
        keys(fxp(B, nfx(B), 1), [[K.bigT, 30], [K.bigT + 0.25, 0]]);
    });

    if (D.charts) for (var chi = 0; chi < D.charts.length; chi++) step("Grafik çizgisi " + chi, function () {
        var G = D.charts[chi], a = G.a, b = G.b;
        var cols = [[D.violet, 16, 35, 40], [G.color || D.cyan, 9, 100, 0]];
        for (var i = 0; i < cols.length; i++) {
            var L = shapeLayer(comp, (i ? "grafik çizgi " : "grafik çizgi gölge ") + chi, [0, 40 * (1 - i)]);
            var gi = group(L); addPath(L, gi, G.pts, false); addStroke(L, gi, cols[i][0], cols[i][1], cols[i][2]);
            gv(L, gi).addProperty("ADBE Vector Filter - Trim");
            keys(gv(L, gi).property(gv(L, gi).numProperties).property("ADBE Vector Trim End"), [[a + 0.05, 0], [a + G.draw, 100]]);
            span(L, a, b);
            if (cols[i][3]) gaussian(L, cols[i][3]); else fx(L, "ADBE Glo2");
            keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.1, 100], [b - 0.12, 100], [b, 0]]);
        }
        var last = G.pts[G.pts.length - 2];
        var dot = shapeLayer(comp, "grafik uç noktası " + chi, last);
        var g2 = group(dot); addEllipse(dot, g2, 34); addFill(dot, g2, [1, 1, 1], 100);
        span(dot, a + G.draw - 0.05, b); fx(dot, "ADBE Glo2");
        keys(tr(dot, "ADBE Opacity"), [[a + G.draw - 0.05, 0], [a + G.draw + 0.1, 100], [b - 0.12, 100], [b, 0]]);
    });

    step("Etiketler (pill)", function () {
        for (var i = 0; i < D.pills.length; i++) {
            var p = D.pills[i], a = p.a, b = p.b, w = p.w, h = 120;
            var S = shapeLayer(comp, "PILL " + p.text, p.pos);
            var gi = group(S); addRect(S, gi, [w, h], [0, 0], 60); addFill(S, gi, [0.04, 0.05, 0.12], 88); addStroke(S, gi, p.color, 4, 100);
            var g2 = group(S); addEllipse(S, g2, 26); addFill(S, g2, p.color, 100);
            gtr(S, g2, "ADBE Vector Position").setValue([-w / 2 + 52, 0]);
            span(S, a, b);
            dropShadow(S, 60, 14, 50);
            var T = textLayer(comp, { name: "PILL yazı " + p.text, text: p.text, size: 58, x: p.pos[0] + 22, y: p.pos[1] + 20 }, { tracking: 0, color: [1, 1, 1] });
            span(T, a, b);
            var lays = [S, T];
            for (var k = 0; k < lays.length; k++) {
                var base = tr(lays[k], "ADBE Position").value;
                keys(tr(lays[k], "ADBE Position"), [[a, [base[0], base[1] + 60]], [a + 0.3, base], [b, [base[0], base[1] - 14]]]);
                keys(tr(lays[k], "ADBE Opacity"), [[a, 0], [a + 0.18, 100], [b - 0.12, 100], [b, 0]]);
                tr(lays[k], "ADBE Rotate Z").setValue(p.rot);
            }
            var gb = gaussian(S, 0); keys(fxp(S, gb, 1), [[a, 20], [a + 0.25, 0]]);
        }
    });

    if (D.cta) step("CTA: 3 gün ücretsiz dene", function () {
        var C = D.cta;
        glassPanel("CTA panel", C.box, C.a, C.b);
        var bw = 560, bh = 110, by = C.btnY;
        var B = shapeLayer(comp, "CTA buton", [540, by]);
        var gi = group(B); addRect(B, gi, [bw, bh], [0, 0], 55); addFill(B, gi, D.violet, 100);
        span(B, C.btnT, C.b);
        fx(B, "ADBE Ramp");
        fxp(B, 1, 1).setValue([540 - bw / 2, by]); fxp(B, 1, 2).setValue(D.cyan);
        fxp(B, 1, 3).setValue([540 + bw / 2, by]); fxp(B, 1, 4).setValue(D.violet);
        fx(B, "ADBE Set Matte3"); fxp(B, 2, 1).setValue(B.index);
        dropShadow(B, 55, 12, 40);
        keys(tr(B, "ADBE Scale"), [[C.btnT, [60, 60]], [C.btnT + 0.3, [100, 100]], [C.btnT + 0.6, [97, 97]], [C.btnT + 0.9, [100, 100]]]);
        keys(tr(B, "ADBE Opacity"), [[C.btnT, 0], [C.btnT + 0.15, 100], [C.b - 0.1, 100], [C.b, 0]]);
        var T = textLayer(comp, { name: "CTA buton yazı", text: C.btnText, size: 56, x: 540, y: by + 20 }, { tracking: 0 });
        span(T, C.btnT, C.b);
        keys(tr(T, "ADBE Scale"), [[C.btnT, [60, 60]], [C.btnT + 0.3, [100, 100]], [C.btnT + 0.6, [97, 97]], [C.btnT + 0.9, [100, 100]]]);
        keys(tr(T, "ADBE Opacity"), [[C.btnT, 0], [C.btnT + 0.15, 100], [C.b - 0.1, 100], [C.b, 0]]);
    });

    if (D.taps) step("Dokunma efekti", function () {
        for (var i = 0; i < D.taps.length; i++) {
            var T = D.taps[i], t = T.t;
            var R = shapeLayer(comp, "DOKUNMA halka " + i, T.pos);
            var gi = group(R); addEllipse(R, gi, 60); addStroke(R, gi, [1, 1, 1], 6, 100);
            span(R, t - 0.05, t + 0.6);
            keys(tr(R, "ADBE Scale"), [[t, [60, 60]], [t + 0.55, [320, 320]]]);
            keys(tr(R, "ADBE Opacity"), [[t, 100], [t + 0.55, 0]]);
            dropShadow(R, 50, 4, 20);
            var Dt = shapeLayer(comp, "DOKUNMA nokta " + i, T.pos);
            var g2 = group(Dt); addEllipse(Dt, g2, 70); addFill(Dt, g2, [1, 1, 1], 70);
            span(Dt, t - 0.12, t + 0.35);
            keys(tr(Dt, "ADBE Scale"), [[t - 0.12, [130, 130]], [t, [85, 85]], [t + 0.3, [100, 100]]]);
            keys(tr(Dt, "ADBE Opacity"), [[t - 0.12, 0], [t, 85], [t + 0.35, 0]]);
            dropShadow(Dt, 40, 4, 16);
        }
    });

    step("Alt koyu zemin (beyaz telefonda altyazı)", function () {
        for (var i = 0; i < D.footers.length; i++) {
            var f = D.footers[i];
            var s = comp.layers.addSolid(D.navy, "Altyazı zemini " + (i + 1), 1080, 1920, 1, D.dur);
            span(s, f[0], f[1]);
            maskRect(s, -100, 1600, 1180, 2100, 190);
            keys(tr(s, "ADBE Opacity"), [[f[0], 0], [f[0] + 0.2, 92], [f[1] - 0.15, 92], [f[1], 0]]);
        }
    });

    step("Altyazılar", function () {
        for (var i = 0; i < D.caps.length; i++) caption(comp, D.caps[i]);
    });

    step("Açılış defocus + kapanış logosu", function () {
        var a = adjLayer(comp, "Açılış defocus", 0, 0.36);
        var gi = gaussian(a, 24);
        keys(fxp(a, gi, 1), [[0, 24], [0.32, 0]]);
        var E = D.end;
        var s = comp.layers.addSolid([0.01, 0.012, 0.03], "Kapanış karartma", 1080, 1920, 1, D.dur);
        span(s, E.fadeA, D.dur);
        keys(tr(s, "ADBE Opacity"), [[E.fadeA, 0], [E.fadeA + 0.3, 100]]);
        var lg = comp.layers.add(imp(D.assets + "logo_full.png"));
        lg.name = "KAPANIŞ logo";
        span(lg, E.logoA, D.dur);
        tr(lg, "ADBE Position").setValue([540, 930]);
        keys(tr(lg, "ADBE Scale"), [[E.logoA, [88, 88]], [D.dur, [100, 100]]], "lin");
        keys(tr(lg, "ADBE Opacity"), [[E.logoA, 0], [E.logoA + 0.25, 100]]);
        fx(lg, "ADBE Glo2");
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try { proj.save(new File(D.aep)); log("saved " + proj.file.fsName); } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
