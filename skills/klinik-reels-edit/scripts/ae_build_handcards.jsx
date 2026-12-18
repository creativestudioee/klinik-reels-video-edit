    // ---------- build: Ronaldo ----------
    app.beginUndoGroup("Ronaldo EDIT build");
    folder = proj.items.addFolder("Ronaldo EDIT assets");
    comp = proj.items.addComp("Ronaldo_EDIT", 1080, 1920, 1, D.dur, D.fps);
    comp.parentFolder = folder;
    var ham = imp(D.ham), hamL, cache = {};
    function asset(f) {
        if (!cache[f]) cache[f] = imp(D.assets + f);
        return cache[f];
    }
    flush();

    step("Ham + zoom per jump cut", function () {
        hamL = comp.layers.add(ham);
        hamL.name = "HAM (zoom her kesimde değişiyor)";
        tr(hamL, "ADBE Anchor Point").setValue([1080, 0]);
        tr(hamL, "ADBE Position").setValue([540, 0]);
        var ks = [];
        for (var i = 0; i < D.hamScale.length; i++) ks.push([D.hamScale[i][0], [D.hamScale[i][1], D.hamScale[i][1]], D.hamScale[i][2]]);
        keys(tr(hamL, "ADBE Scale"), ks);
        for (i = 0; i < D.cuts.length; i++) comp.markerProperty.setValueAtTime(D.cuts[i], new MarkerValue("jump cut"));
    });
    flush();

    step("Teeth close-up cards", function () {
        for (var i = 0; i < D.close.length; i++) {
            var C = D.close[i];
            var L = comp.layers.add(asset(C.file));
            L.name = C.name;
            L.inPoint = C["in"]; L.outPoint = C.out;
            keys(tr(L, "ADBE Position"), C.pos);
            keys(tr(L, "ADBE Scale"), C.scale);
            keys(tr(L, "ADBE Opacity"), C.op);
            dropShadow(L, 50, 12, 50);
            if (C.ring) {
                var Rg = shapeLayer(C.name + " halka", [0, 0]);
                Rg.parent = L;
                tr(Rg, "ADBE Position").setValue(C.ring.at);
                Rg.inPoint = C.ring.t - 0.05; Rg.outPoint = C.out;
                var gi = group(Rg);
                addEllipse(Rg, gi, C.ring.d);
                addStroke(Rg, gi, D.green[0], 7, 100);
                keys(tr(Rg, "ADBE Scale"), [[C.ring.t, [60, 60]], [C.ring.t + 0.35, [100, 100], "ease"]]);
                keys(tr(Rg, "ADBE Opacity"), [[C.ring.t, 0], [C.ring.t + 0.25, 100], [C.out - 0.25, 100], [C.out, 0]]);
                dropShadow(Rg, 55, 3, 12);
            }
        }
    });
    flush();

    step("Hand-tracked photo cards", function () {
        for (var i = 0; i < D.hands.length; i++) {
            var Hc = D.hands[i];
            var L = comp.layers.add(asset(Hc.file));
            L.name = Hc.name + " (el takibi)";
            L.parent = hamL;
            L.inPoint = Hc["in"]; L.outPoint = Hc.out;
            tr(L, "ADBE Anchor Point").setValue([300, 750]);
            keys(tr(L, "ADBE Position"), Hc.pos);
            keys(tr(L, "ADBE Scale"), Hc.scale);
            keys(tr(L, "ADBE Rotate Z"), Hc.rot);
            dropShadow(L, 55, 14, 60);
            var Tl = textLayer({ name: Hc.name + " etiket", text: Hc.label, size: 120, x: 300, y: -40, just: "c" });
            Tl.parent = L;
            tr(Tl, "ADBE Position").setValue([300, -40]);
            Tl.inPoint = Hc["in"]; Tl.outPoint = Hc.out;
            gradient(Tl, 120);
            dropShadow(Tl, 60, 4, 30);
        }
    });
    flush();

    step("Captions (" + D.caps.length + " lines)", function () {
        for (var i = 0; i < D.caps.length; i++) caption(D.caps[i]);
    });
    flush();

    step("Opening defocus", function () {
        var a = adjLayer("Açılış defocus", 0, 0.34);
        fx(a, "ADBE Gaussian Blur 2");
        keys(fxp(a, 1, 1), [[0, 24], [0.3, 0, "ease"]]);
        fxp(a, 1, 3).setValue(1);
    });

    step("Music + SFX", function () {
        var mus = comp.layers.add(asset(D.music.file));
        mus.name = "MÜZİK (kapatırsan müziksiz versiyon)";
        mus.startTime = -D.music.offset;
        mus.inPoint = 0; mus.outPoint = D.dur;
        var db = D.music.db;
        keys(mus.property("ADBE Audio Group").property("ADBE Audio Levels"),
             [[0, [-60, -60]], [0.3, [db, db]], [D.dur - 0.8, [db, db]], [D.dur, [-60, -60]]]);
        mus.moveToEnd();
        for (var i = 0; i < D.sfx.length; i++) {
            var L = comp.layers.add(asset(D.sfx[i][0]));
            L.name = "SFX " + D.sfx[i][0].replace(".mp3", "");
            L.startTime = D.sfx[i][1];
            L.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([D.sfx[i][2], D.sfx[i][2]]);
            L.moveToEnd();
        }
    });

    step("Font check", function () {
        log("    font used: " + comp.layer("CAP 01 L2").property("ADBE Text Properties").property("ADBE Text Document").value.font);
    });

    app.endUndoGroup();
    comp.openInViewer();
    log("layers: " + comp.numLayers);
    try {
        proj.save(new File(D.proj));
        log("saved " + proj.file.fsName);
    } catch (e) { log("ERR save " + e.toString()); }
    flush();
})();
