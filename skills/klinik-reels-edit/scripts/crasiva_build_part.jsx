    // ---------- build (Crasiva 2 · glow + typing + kutu B-roll) ----------
    app.beginUndoGroup(D.compName + " build");
    var old = find(D.compName); if (old) old.remove();
    var oldF = find(D.compName + " assets"); if (oldF) oldF.remove();
    folder = proj.items.addFolder(D.compName + " assets");
    comp = proj.items.addComp(D.compName, 1080, 1920, 1, D.dur, D.fps);
    comp.parentFolder = folder;
    comp.bgColor = [0, 0, 0];
    comp.motionBlur = true;
    try { comp.shutterAngle = 200; } catch (e) {}
    var ham = imp(D.ham);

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

    step("Ses: konuşma + müzik + SFX", function () {
        var v = comp.layers.add(imp(D.assets + "voice.wav"));
        v.name = "SES (mp3.mp3 temizlenmiş, -14 LUFS)";
        v.startTime = D.voiceOffset;
        span(v, 0, D.dur);
        var mus = comp.layers.add(imp(D.assets + D.music.file));
        mus.name = "MÜZİK (kapatırsan müziksiz versiyon)";
        mus.startTime = -D.music.offset;
        span(mus, 0, D.dur);
        var db = D.music.db;
        keys(mus.property("ADBE Audio Group").property("ADBE Audio Levels"),
             [[0, [-50, -50]], [0.4, [db, db]], [D.dur - 1.0, [db, db]], [D.dur, [-60, -60]]]);
        for (var i = 0; i < D.sfx.length; i++) {
            var L = comp.layers.add(imp(D.assets + D.sfx[i][0]));
            L.name = "SFX " + D.sfx[i][0].replace(".mp3", "") + " @" + D.sfx[i][1];
            L.startTime = D.sfx[i][1];
            L.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([D.sfx[i][2], D.sfx[i][2]]);
        }
    });

    step("HAM (renk düzenlenmiş, yavaş zoom)", function () {
        var h = comp.layers.add(ham);
        h.name = "HAM (color graded, kesme yok)";
        h.audioEnabled = false;
        tr(h, "ADBE Anchor Point").setValue([1080, 1536]);
        tr(h, "ADBE Position").setValue([540, 768]);
        var ks = [];
        for (var i = 0; i < D.hamScale.length; i++) ks.push([D.hamScale[i][0], [D.hamScale[i][1], D.hamScale[i][1]], "ease"]);
        keys(tr(h, "ADBE Scale"), ks);
    });

    step("Kutu B-roll (box, sağdan/soldan)", function () {
        var B = D.box;
        for (var i = 0; i < D.boxes.length; i++) {
            var c = D.boxes[i], a = c[2], b = c[3], src = c[4], fy = c[5], side = c[6];
            var it = imp(D.assets + c[0]);
            var pc = proj.items.addComp(c[1], B.w, B.h, 1, it.duration, D.fps);
            pc.parentFolder = folder;
            var f = pc.layers.add(it);
            f.audioEnabled = false;
            var sc = Math.max(B.w / it.width, B.h / it.height) * 104;
            var hh = it.height * sc / 100;
            var py = B.h / 2 + (0.5 - fy) * hh;
            py = Math.max(B.h - hh / 2, Math.min(hh / 2, py));
            tr(f, "ADBE Position").setValue([B.w / 2, py]);
            keys(tr(f, "ADBE Scale"), [[0, [sc, sc]], [it.duration, [sc * 1.08, sc * 1.08]]], "lin");
            var mt = pc.layers.addShape();
            mt.name = "yuvarlak köşe";
            tr(mt, "ADBE Position").setValue([B.w / 2, B.h / 2]);
            var g = group(mt); addRect(mt, g, [B.w, B.h], [0, 0], B.r); addFill(mt, g, [1, 1, 1], 100);
            f.setTrackMatte(mt, TrackMatteType.ALPHA);
            var bd = pc.layers.addShape();
            bd.name = "beyaz kenar";
            tr(bd, "ADBE Position").setValue([B.w / 2, B.h / 2]);
            var g2 = group(bd); addRect(bd, g2, [B.w - 4, B.h - 4], [0, 0], B.r - 2); addStroke(bd, g2, [1, 1, 1], 4, 92);
            // alt kenarda dolan ince ilerleme çizgisi (motion graphic detay)
            var pb = pc.layers.addShape();
            pb.name = "ilerleme çizgisi";
            tr(pb, "ADBE Position").setValue([0, 0]);
            var g3 = group(pb);
            addPath(pb, g3, [[34, B.h - 26], [B.w - 34, B.h - 26]], false);
            addStroke(pb, g3, [1, 1, 1], 5, 95);
            gv(pb, g3).addProperty("ADBE Vector Filter - Trim");
            var trim = gv(pb, g3).property(gv(pb, g3).numProperties);
            keys(trim.property("ADBE Vector Trim End"), [[src, 0], [src + (b - a), 100]], "lin");
            glow(pb, D.blue, 100, 14);

            var L = comp.layers.add(pc);
            L.name = c[1];
            L.startTime = a - src;
            span(L, a, b);
            L.motionBlur = true;
            var x = side > 0 ? B.xr : B.xl, xo = x + side * 520;
            keys(tr(L, "ADBE Position"), [[a, [xo, B.y + 40]], [a + 0.50, [x, B.y]], [b - 0.36, [x, B.y - 14]], [b, [xo, B.y - 30]]]);
            keys(tr(L, "ADBE Rotate Z"), [[a, side * 9], [a + 0.50, 0], [b - 0.36, 0], [b, side * 7]]);
            keys(tr(L, "ADBE Scale"), [[a, [88, 88]], [a + 0.50, [100, 100]], [b - 0.36, [102, 102]], [b, [92, 92]]]);
            keys(tr(L, "ADBE Opacity"), [[a, 0], [a + 0.22, 100], [b - 0.18, 100], [b, 0]]);
            glow(L, D.blue, 70, 46);                          // mavi glow
            dropShadow(L, 55, 14, 50);                        // derinlik gölgesi
        }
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
