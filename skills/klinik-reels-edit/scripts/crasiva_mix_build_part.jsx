    // ---------- build (Crasiva · Karışık · yorumlar + müzikli gülüş montajı) ----------
    app.beginUndoGroup(D.compName + " build");
    var old = find(D.compName); if (old) old.remove();
    var oldF = find(D.compName + " assets"); if (oldF) oldF.remove();
    folder = proj.items.addFolder(D.compName + " assets");
    comp = proj.items.addComp(D.compName, 1080, 1920, 1, D.dur, D.fps);
    comp.parentFolder = folder;
    comp.bgColor = [0, 0, 0];
    comp.motionBlur = true;
    try { comp.shutterAngle = 200; } catch (e) {}

    function glow(L, col, op, soft) {  // distance 0 drop shadow = yumuşak glow
        fx(L, "ADBE Drop Shadow");
        var i = nfx(L);
        fxp(L, i, 1).setValue(col);
        pct(fxp(L, i, 2), op);
        fxp(L, i, 4).setValue(0);
        fxp(L, i, 5).setValue(soft);
        return i;
    }
    function animator(L, name) {
        var anims = L.property("ADBE Text Properties").property("ADBE Text Animators");
        var an = anims.addProperty("ADBE Text Animator");
        an.name = name;
        return anims.numProperties;
    }
    function anProps(L, ai) { return L.property("ADBE Text Properties").property("ADBE Text Animators").property(ai).property("ADBE Text Animator Properties"); }
    function anSel(L, ai, basedOn, smooth) {
        var an = L.property("ADBE Text Properties").property("ADBE Text Animators").property(ai);
        an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        an = L.property("ADBE Text Properties").property("ADBE Text Animators").property(ai);
        var sel = an.property("ADBE Text Selectors").property(1);
        var adv = sel.property("ADBE Text Range Advanced");
        adv.property("ADBE Text Range Units").setValue(2);       // index
        adv.property("ADBE Text Range Type2").setValue(basedOn); // 1 karakter, 3 kelime
        if (smooth !== undefined) { try { adv.property("ADBE Text Selector Smoothness").setValue(smooth); } catch (e) {} }
        return L.property("ADBE Text Properties").property("ADBE Text Animators").property(ai).property("ADBE Text Selectors").property(1);
    }

    step("Ses: yorumlar + müzik + SFX", function () {
        var mus = comp.layers.add(imp(D.assets + D.music.file));
        mus.name = "MÜZİK (kapatırsan müziksiz versiyon)";
        mus.startTime = -D.music.offset;
        span(mus, 0, D.dur);
        var u = D.music.under, f = D.music.full, e = D.hamEnd;
        keys(mus.property("ADBE Audio Group").property("ADBE Audio Levels"),
             [[0, [-50, -50]], [0.5, [u, u]], [e - 0.35, [u, u]], [e, [f, f]], [D.dur - 1.2, [f, f]], [D.dur, [-60, -60]]]);
        for (var i = 0; i < D.sfx.length; i++) {
            var L = comp.layers.add(imp(D.assets + D.sfx[i][0]));
            L.name = "SFX " + D.sfx[i][0].replace(".mp3", "") + " @" + D.sfx[i][1];
            L.startTime = D.sfx[i][1];
            L.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([D.sfx[i][2], D.sfx[i][2]]);
        }
    });

    step("Yorumlar (5 hasta)", function () {
        for (var i = 0; i < D.segs.length; i++) {
            var s = D.segs[i];
            var h = comp.layers.add(imp(D.assets + s.file));
            h.name = s.name;
            h.startTime = s.a;
            span(h, s.a, s.b);
            tr(h, "ADBE Position").setValue([540, 960]);
            keys(tr(h, "ADBE Scale"), [[s.a, [s.s0, s.s0]], [s.b, [s.s1, s.s1]]], "lin");
            if (i > 0) {  // yumuşak geçiş: kesmede kısa blur -> net (siyaha düşmez)
                var gb = gaussian(h, 0);
                keys(fxp(h, gb, 1), [[s.a, 14], [s.a + 0.16, 0]]);
            }
        }
    });

    step("Gülüş montajı (müzik vuruşunda, yumuşak geçişler)", function () {
        for (var i = 0; i < D.shots.length; i++) {
            var s = D.shots[i], a = s[2], b = s[3], last = i == D.shots.length - 1;
            var L = comp.layers.add(imp(D.assets + s[0]));
            L.name = s[1];
            L.audioEnabled = false;
            L.startTime = a - 0.2;
            span(L, a, last ? D.dur : b + 0.2);
            tr(L, "ADBE Position").setValue([540, 960]);
            L.motionBlur = true;
            var z = 83.34;
            keys(tr(L, "ADBE Scale"), [[a, [z * 1.06, z * 1.06]], [a + 0.5, [z * 1.01, z * 1.01]], [last ? D.dur : b + 0.2, [z * 1.045, z * 1.045], "lin"]]);
            keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.2, 100]]);
            var gb = gaussian(L, 0);
            keys(fxp(L, gb, 1), [[a, i == 0 ? 30 : 18], [a + 0.24, 0]]);
            if (i == 0) {
                var fl = comp.layers.addSolid([1, 1, 1], "drop yumuşak flaş", 1080, 1920, 1, D.dur);
                span(fl, a - 0.05, a + 0.40);
                keys(tr(fl, "ADBE Opacity"), [[a - 0.05, 0], [a, 30], [a + 0.40, 0]]);
            }
        }
        var fo = comp.layers.addSolid([0, 0, 0], "Son kararma", 1080, 1920, 1, D.dur);
        span(fo, D.dur - 0.6, D.dur);
        keys(tr(fo, "ADBE Opacity"), [[D.dur - 0.6, 0], [D.dur, 100]]);
    });

    step("Altyazılar (glow, typing + kayan kelimeler)", function () {
        for (var i = 0; i < D.caps.length; i++) {
            var d = D.caps[i];
            var L = textLayer(comp, d, { tracking: d.kind == "type" ? 0 : -14 });
            L.motionBlur = true;
            if (d.kind == "type") {
                // TYPING: harf harf belirir
                var ai = animator(L, "Typing");
                anProps(L, ai).addProperty("ADBE Text Opacity");
                anProps(L, ai).property("ADBE Text Opacity").setValue(0);
                var sel = anSel(L, ai, 1, 0);
                sel.property("ADBE Text Index End").setValue(d.nchar + 2);
                var ks = [];
                for (var k = 0; k < d.typeKeys.length; k++) ks.push([d.typeKeys[k][0], d.typeKeys[k][1], "hold"]);
                keys(sel.property("ADBE Text Index Start"), ks);
                glow(L, D.navy, 95, d.size * 0.22);
                glow(L, D.blue, 75, d.size * 0.45);
                keys(tr(L, "ADBE Opacity"), [[d.out - 0.10, 100], [d.out, 0]]);
                // imleç
                var cu = comp.layers.addShape();
                cu.name = d.name.replace("L1 (typing)", "imleç");
                var gc = group(cu); addRect(cu, gc, [Math.round(d.size * 0.08), Math.round(d.size * 0.86)], [0, 0], 2); addFill(cu, gc, [1, 1, 1], 100);
                var ck = [];
                for (k = 0; k < d.cursor.length; k++) ck.push([d.cursor[k][0], [d.cursor[k][1] + d.size * 0.07, d.y - d.size * 0.33], "hold"]);
                keys(tr(cu, "ADBE Position"), ck);
                var tEnd = d.cursor[d.cursor.length - 1][0];
                tr(cu, "ADBE Opacity").expression = "var e=" + tEnd + "; time<e ? 100 : (Math.floor((time-e)*3.4)%2==0 ? 100 : 0)";
                glow(cu, D.blue, 100, 16);
                span(cu, d["in"], d.out);
            } else {
                // SLIDE: kelime kelime yandan kayar, blur -> net
                var aj = animator(L, "Kayarak giriş");
                var P = anProps(L, aj);
                P.addProperty("ADBE Text Opacity"); anProps(L, aj).property("ADBE Text Opacity").setValue(0);
                anProps(L, aj).addProperty("ADBE Text Position 3D"); anProps(L, aj).property("ADBE Text Position 3D").setValue([d.side * d.size * 1.6, 0, 0]);
                anProps(L, aj).addProperty("ADBE Text Blur"); anProps(L, aj).property("ADBE Text Blur").setValue([d.size * 0.30, d.size * 0.05]);
                anProps(L, aj).addProperty("ADBE Text Scale 3D"); anProps(L, aj).property("ADBE Text Scale 3D").setValue([118, 118, 100]);
                var s2 = anSel(L, aj, 3);
                s2.property("ADBE Text Index End").setValue(d.times.length);
                var ks2 = [], last = -1;
                for (var k2 = 0; k2 < d.times.length; k2++) {
                    var t0 = Math.max(d.times[k2], last + 0.01), t1 = t0 + 0.30;
                    ks2.push([t0, k2, "lin"]); ks2.push([t1, k2 + 1, "lin"]);
                    last = t1;
                }
                for (k2 = 1; k2 < ks2.length; k2++) if (ks2[k2][0] <= ks2[k2 - 1][0]) ks2[k2][0] = ks2[k2 - 1][0] + 0.005;
                keys(s2.property("ADBE Text Index Start"), ks2);
                if (d.hl) {  // vurgu kelimesi: koyu mavi dolgu, beyaz glow ile
                    var ah = animator(L, "Koyu mavi vurgu");
                    anProps(L, ah).addProperty("ADBE Text Fill Color");
                    anProps(L, ah).property("ADBE Text Fill Color").setValue(D.dark);
                    var s3 = anSel(L, ah, 3);
                    s3.property("ADBE Text Index Start").setValue(d.hl[0]);
                    s3.property("ADBE Text Index End").setValue(d.hl[1]);
                }
                glow(L, [1, 1, 1], d.hl ? 100 : 45, d.size * (d.hl ? 0.07 : 0.10));   // ince beyaz hale
                if (d.hl) glow(L, [1, 1, 1], 70, d.size * 0.16);
                glow(L, D.blue, 100, d.size * 0.34);                  // mavi glow
                glow(L, D.navy, 80, d.size * 0.75);                   // geniş koyu mavi glow
                keys(tr(L, "ADBE Opacity"), [[d.out - 0.10, 100], [d.out, 0]]);
            }
        }
    });

    step("Açılış defocus", function () {
        var a = adjLayer(comp, "Açılış defocus", 0, 0.36);
        var gi = gaussian(a, 24);
        keys(fxp(a, gi, 1), [[0, 24], [0.32, 0]]);
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try { proj.save(new File(D.aep)); log("saved " + proj.file.fsName); } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
