/* The lab bench: Bea the Beaker and living specimens from the starter stories, drawn with ND.stage (nd-stage.js).
     ASN.bench(el, { have: ["wombat","bear","bee"], onAct(name, state) })  -> { act(name), dispose() }
     ASN.mini(el, "dog", { onAct })                                        one specimen, for an article page
   Every movement is something the study in that story reports, or an idea the story names as an idea:
     wombat  a cube stays on the slope where a ball rolls off     bear  dries into a tun, wakes with a drop of water
     bee     walks to a ball and rolls it, no food in sight       dog   raises the inner eyebrows
     rat     squeaks when tickled (rings stand for sound too high for us to hear)
   Drawn, not measured: sizes are cute, not to scale (the page says so). Toon shading + ink outlines = the app's stickers.
   Reduced motion: the pose changes at once, nothing travels. */
(function () {
  var A = window.ASN = window.ASN || {};
  var INK = '#2b2a4c';

  function ease(p) { return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  function out(p) { return 1 - Math.pow(1 - p, 3); }
  function clamp(x) { return Math.max(0, Math.min(1, x)); }
  function span(p, a, b) { return clamp((p - a) / (b - a)); }

  /* ------------------------------------------------------------ the toy box: toon materials with an ink outline */
  function kit(ctx) {
    var T = ctx.THREE, steps = new Uint8Array([140, 140, 140, 255, 205, 205, 205, 255, 255, 255, 255, 255]);
    var ramp = new T.DataTexture(steps, 3, 1, T.RGBAFormat); ramp.minFilter = ramp.magFilter = T.NearestFilter; ramp.needsUpdate = true;
    var mats = {}, lines = {};
    var K = { T: T };
    K.mat = function (c, o) {
      var key = c + (o || 1);
      if (!mats[key]) mats[key] = new T.MeshToonMaterial({ color: c, gradientMap: ramp, transparent: !!o, opacity: o || 1, depthWrite: !o });
      return mats[key];
    };
    K.line = function (w) {
      if (!lines[w]) lines[w] = new T.ShaderMaterial({ side: T.BackSide, uniforms: { w: { value: w }, c: { value: new T.Color(INK) } },
        vertexShader: 'uniform float w; void main(){ vec4 p = modelViewMatrix * vec4(position,1.); vec3 n = normalize(normalMatrix * normal); p.xyz += n * w; gl_Position = projectionMatrix * p; }',
        fragmentShader: 'uniform vec3 c; void main(){ gl_FragColor = vec4(c,1.); }' });
      return lines[w];
    };
    K.mesh = function (geo, c, o) {
      o = o || {};
      var m = new T.Mesh(geo, typeof c === 'string' ? K.mat(c, o.glass) : c);
      if (o.at) m.position.set(o.at[0], o.at[1], o.at[2]);
      if (o.size) m.scale.set(o.size[0], o.size[1], o.size[2]);
      if (o.turn) m.rotation.set(o.turn[0], o.turn[1], o.turn[2]);
      if (!o.glass && !o.flat) { m.castShadow = true; m.receiveShadow = true; }
      if (o.line !== 0 && !o.glass) m.add(new T.Mesh(geo, K.line(o.line || .028)));
      if (o.to) o.to.add(m);
      return m;
    };
    K.ball = function (r, c, o) { return K.mesh(new T.SphereGeometry(r, 28, 20), c, o); };
    K.pill = function (r, l, c, o) { return K.mesh(new T.CapsuleGeometry(r, l, 6, 16), c, o); };
    K.box = function (w, h, d, r, c, o) {          // a box with round edges, so the outline closes at the corners
      var g = new T.BoxGeometry(w, h, d, 6, 6, 6), p = g.attributes.position, n = g.attributes.normal, v = new T.Vector3(), q = new T.Vector3();
      for (var i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i);
        q.set(Math.max(-w / 2 + r, Math.min(w / 2 - r, v.x)), Math.max(-h / 2 + r, Math.min(h / 2 - r, v.y)), Math.max(-d / 2 + r, Math.min(d / 2 - r, v.z)));
        v.sub(q); if (v.lengthSq() < 1e-9) v.fromBufferAttribute(n, i);
        v.normalize(); n.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, q.x + v.x * r, q.y + v.y * r, q.z + v.z * r);
      }
      return K.mesh(g, c, o);
    };
    K.group = function (to, x, y, z) { var g = new T.Group(); g.position.set(x || 0, y || 0, z || 0); if (to) to.add(g); return g; };
    K.eyes = function (to, x, y, z, gap, r) {      // two shiny eyes, looking along +x
      [-1, 1].forEach(function (s) {
        K.ball(r, INK, { at: [x, y, z + s * gap], line: 0, flat: 1, to: to });
        K.ball(r * .36, '#ffffff', { at: [x + r * .78, y + r * .42, z + s * gap - s * r * .1], line: 0, flat: 1, to: to });
      });
    };
    K.lights = function (small) {
      ctx.scene.add(new T.HemisphereLight('#ffffff', '#cfc4f5', 1.5));
      var sun = new T.DirectionalLight('#fff3dd', 2.1); sun.position.set(-3.5, 7, 5); sun.castShadow = true;
      sun.shadow.mapSize.set(small ? 512 : 1024, small ? 512 : 1024); sun.shadow.radius = 3; sun.shadow.bias = -.002; sun.shadow.normalBias = .03;
      var c = sun.shadow.camera; c.left = -7; c.right = 7; c.top = 5; c.bottom = -4; c.near = 1; c.far = 20;
      ctx.scene.add(sun); ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
    };
    return K;
  }

  /* A specimen = { group, act() -> name of the new state, frame(t, dt), hit: [meshes] }. p runs 0..1 while it acts. */
  function runner(secs, still) {
    var r = { p: 1, on: false };
    r.go = function () { r.on = true; r.p = still() ? 1 : 0; };
    r.step = function (dt) { if (r.on) { r.p = Math.min(1, r.p + dt / secs); if (r.p >= 1) r.on = false; } return r.p; };
    return r;
  }

  var MAKE = {};

  /* ------------------------------------------------------------ wombat: cube against ball on a slope */
  MAKE.wombat = function (K, still) {
    var g = K.group(), T = K.T, tilt = -.27, run = runner(3.4, still), n = 0;
    var hill = K.group(g, .55, .58, .1); hill.rotation.z = tilt;
    K.box(3.1, .16, 1.9, .07, '#8fe3cb', { to: hill });
    K.box(.5, .95, 1.5, .1, '#c9a27a', { at: [-.75, .32, .1], to: g });
    K.box(1.55, .16, 1.9, .07, '#8fe3cb', { at: [-1.6, 1.0, .1], to: g });
    K.box(.4, .95, 1.5, .1, '#c9a27a', { at: [-2.05, .45, .1], to: g });
    var w = K.group(g, -1.68, 1.08, .1), fur = '#a98467', dark = '#8a6950';
    var body = K.ball(.62, fur, { at: [0, .62, 0], size: [1.22, .92, .95], to: w });
    var head = K.group(w, -.78, .74, 0); head.scale.setScalar(.95);
    K.ball(.42, fur, { size: [1, .92, 1.02], to: head });
    K.ball(.17, '#5b4338', { at: [-.38, .02, 0], size: [.75, .75, 1.35], to: head });
    [-1, 1].forEach(function (s) { K.ball(.13, dark, { at: [.08, .38, s * .24], size: [.7, 1, .8], to: head }); });
    var eyes = K.group(head); eyes.rotation.y = Math.PI; K.eyes(eyes, .33, .14, 0, .2, .062);
    [[-.4, .28], [-.4, -.28], [.42, .28], [.42, -.28]].forEach(function (q) { K.pill(.15, .16, dark, { at: [q[0], .2, q[1]], to: w }); });
    var poo = '#6d4c3a';
    var cube = K.box(.36, .36, .36, .06, poo, { to: hill }), ball = K.ball(.2, poo, { to: hill });
    var dent = K.ball(.05, '#a98467', { at: [.17, .06, .09], line: 0, flat: 1, to: ball }), dent2 = dent.clone(); dent2.position.set(-.16, -.1, .06); ball.add(dent2);
    function pose(p) {
      var drop = out(span(p, .12, .3)), roll = span(p, .3, .95); roll = roll * roll * (3 - 2 * roll);
      var x0 = -1.2;
      cube.position.set(x0 + .75 * drop, .26 + (1 - drop) * .5, .42); cube.rotation.set(0, .25, (1 - drop) * 1.4);
      cube.scale.setScalar(Math.max(.001, span(p, .1, .2)));
      ball.scale.setScalar(Math.max(.001, span(p, .1, .2)));
      var far = 2.25 * roll + .75 * drop, x = x0 + far, y = .28 + (1 - drop) * .5, over = Math.max(0, x - 1.45);
      ball.position.set(x, y - (over > 0 ? Math.min(.02, over * .4) : 0), -.42); ball.rotation.z = -far / .2;
      var squat = Math.sin(clamp(p / .3) * Math.PI);
      body.scale.set(1.22 + squat * .06, .92 - squat * .1, .95 + squat * .05); head.position.y = .74 + squat * .07;
    }
    pose(1);
    return { group: g, hit: [g], act: function () { n++; run.go(); return 'rolled'; },
      frame: function (t, dt) { pose(run.step(dt)); if (!still()) head.rotation.z = Math.sin(t * 1.3) * .03; } };
  };

  /* ------------------------------------------------------------ water bear: dry tun and back, under a lens */
  MAKE.bear = function (K, still) {
    var g = K.group(), T = K.T, run = runner(2.6, still), dry = false, skin = '#f3b7a4';
    K.mesh(new T.CylinderGeometry(1.32, 1.25, .2, 48), '#d6ecff', { at: [0, .1, 0], to: g });
    var wet = K.mesh(new T.CylinderGeometry(1.16, 1.16, .03, 48), '#7cc7f2', { at: [0, .215, 0], glass: .85, to: g });
    var b = K.group(g, .1, .68, 0), seg = [], legs = [];
    b.rotation.y = -.45;
    [[-.78, .36], [-.36, .47], [.12, .5], [.56, .42]].forEach(function (s) { seg.push({ m: K.ball(s[1], skin, { to: b }), x: s[0], r: s[1] }); });
    var face = K.group(b, -.98, .04, 0);
    K.ball(.27, skin, { size: [1, .92, .95], to: face });
    K.mesh(new T.CylinderGeometry(.1, .13, .16, 18), '#f09c86', { at: [-.27, -.04, 0], turn: [0, 0, Math.PI / 2], to: face });
    var eyes = K.group(face); eyes.rotation.y = Math.PI; K.eyes(eyes, .17, .13, 0, .13, .045);
    seg.forEach(function (s, i) {
      [-1, 1].forEach(function (side) {
        var leg = K.group(b, s.x + .05, -.26, side * s.r * .62); leg.rotation.x = -side * .45;
        K.pill(.12, .16, skin, { at: [0, -.12, 0], to: leg });
        [-1, 0, 1].forEach(function (k) { K.ball(.032, INK, { at: [k * .06 - .02, -.29, side * .04], line: 0, flat: 1, to: leg }); });
        legs.push({ g: leg, i: i, side: side });
      });
    });
    var drip = K.ball(.13, '#7cc7f2', { size: [1, 1.3, 1], to: g, line: .02 });
    var pip = K.group(g, .62, 2.45, -.25); pip.rotation.z = -.2;
    K.mesh(new T.CylinderGeometry(.07, .025, .8, 16), '#d6ecff', { to: pip }); K.ball(.17, '#d6408a', { at: [0, .55, 0], size: [1, 1.35, 1], to: pip });
    // the magnifying glass
    var lens = K.group(g, 0, 1.0, 1.05); lens.rotation.x = -.42;
    K.mesh(new T.TorusGeometry(1.12, .075, 12, 56), '#6c4fd8', { to: lens });
    K.mesh(new T.CircleGeometry(1.08, 48), '#ffffff', { glass: .1, to: lens });
    var stick = K.group(lens); stick.rotation.z = -2.35; K.pill(.1, .8, '#6c4fd8', { at: [0, 1.65, 0], to: stick }); lens.traverse(function (o) { o.castShadow = false; });
    function pose(p, t) {
      var c = dry ? ease(span(p, 0, .8)) : 1 - ease(span(p, .35, 1));       // c: 0 awake, 1 curled into a tun
      seg.forEach(function (s, i) {
        s.m.position.set(s.x * (1 - .72 * c), -.02 * c, 0);
        s.m.scale.set(1 - .12 * c, (1 - .2 * c) * (1 + .02 * Math.sin(t * 2 + i) * (1 - c)), 1 - .06 * c);
      });
      face.position.x = -.98 + .74 * c; face.scale.setScalar(Math.max(.001, 1 - c * .97));
      legs.forEach(function (l) {
        l.g.scale.setScalar(Math.max(.001, 1 - c)); l.g.position.x = seg[l.i].x * (1 - .6 * c) + .05;
        l.g.rotation.z = still() ? 0 : Math.sin(t * 3.2 + l.i * 1.4 + l.side) * .35 * (1 - c);
      });
      b.position.y = .68 - .2 * c; b.scale.setScalar(.84);
      wet.scale.setScalar(Math.max(.001, dry ? 1 - ease(span(p, 0, .7)) : ease(span(p, .25, .7))));
      var f = dry ? 0 : span(p, 0, .32);
      drip.visible = !dry && p < .34; drip.position.set(.55, 2.0 - 1.55 * f * f, -.1);
    }
    pose(1, 0);
    return { group: g, hit: [g], state: function () { return dry ? 'dry' : 'awake'; },
      act: function () { dry = !dry; run.go(); return dry ? 'dry' : 'awake'; },
      frame: function (t, dt) { pose(run.step(dt), t); } };
  };

  /* ------------------------------------------------------------ bumblebee: rolls a wooden ball */
  MAKE.bee = function (K, still) {
    var g = K.group(), T = K.T, run = runner(3.2, still), dir = 1, R = .46;
    K.box(3.5, .16, 2, .07, '#fff1b8', { at: [0, .08, 0], to: g });
    var ball = K.group(g, 0, .16 + R, .15);
    K.ball(R, '#e0a462', { to: ball });
    K.mesh(new T.TorusGeometry(R * .99, .035, 8, 40), '#d6408a', { line: 0, to: ball, turn: [0, Math.PI / 2, 0] });
    K.mesh(new T.TorusGeometry(R * .99, .035, 8, 40), '#6c4fd8', { line: 0, to: ball, turn: [Math.PI / 2, 0, 0] });
    [['#8fe3cb', 1.35, -.62, .2], ['#f29a86', -1.3, .72, .2], ['#8db9f2', .3, -.75, .17]].forEach(function (q) { K.ball(q[3], q[0], { at: [q[1], .16 + q[3], q[2]], to: g }); });
    var bee = K.group(g, 0, .6, .15), y = '#ffcf33', d = '#33304f', inn = K.group(bee);
    K.ball(.36, y, { at: [0, .1, 0], to: inn });                               // furry front
    K.ball(.38, d, { at: [-.3, .1, 0], size: [.8, 1, 1], to: inn });
    K.ball(.38, y, { at: [-.5, .08, 0], size: [.8, .98, .98], to: inn });
    K.ball(.33, d, { at: [-.7, .04, 0], size: [.8, 1, 1], to: inn });
    K.ball(.23, '#ffffff', { at: [-.88, 0, 0], size: [.9, 1, 1], to: inn });
    var head = K.group(inn, .36, .06, 0); K.ball(.23, d, { to: head });
    [-1, 1].forEach(function (s) {
      K.ball(.085, '#ffffff', { at: [.15, .06, s * .13], line: 0, flat: 1, to: head }); K.ball(.05, '#111127', { at: [.215, .06, s * .14], line: 0, flat: 1, to: head });
      var a = K.group(head, .08, .17, s * .09); a.rotation.set(s * .35, 0, -.5); K.pill(.022, .2, d, { at: [0, .12, 0], line: 0, to: a });
    });
    var wings = [-1, 1].map(function (s) {
      var w = K.group(inn, -.08, .42, s * .12);
      w.rotation.y = s * .25; K.mesh(new T.SphereGeometry(.32, 20, 12), '#d9efff', { at: [-.16, .2, s * .24], size: [1.1, .8, .14], turn: [s * .75, 0, .5], line: .022, to: w }); return { g: w, s: s };
    });
    var feet = [];
    [[.2, 0], [-.05, 1], [-.32, 2]].forEach(function (q) { [-1, 1].forEach(function (s) {
      var l = K.group(inn, q[0], -.12, s * .24); l.rotation.x = -s * .5; K.pill(.04, .24, d, { at: [0, -.16, 0], line: 0, to: l }); feet.push({ g: l, i: q[1], s: s }); }); });
    function pose(p, t) {
      var move = ease(span(p, .04, .96)), x = dir * (-.62 + 1.24 * move), going = !still() && p > .04 && p < .96;
      ball.position.x = x + dir * .22; ball.rotation.z = -(x) / R;
      bee.position.x = x - dir * .62; bee.rotation.y = dir > 0 ? 0 : Math.PI;
      inn.rotation.z = .2 + (going ? Math.sin(t * 16) * .03 : 0); inn.position.y = going ? Math.abs(Math.sin(t * 14)) * .04 : 0;
      wings.forEach(function (w) { w.g.rotation.x = w.s * (still() ? .1 : going ? Math.sin(t * 60) * .3 : Math.max(0, Math.sin(t * .9) - .92) * Math.sin(t * 60) * 3); });
      feet.forEach(function (f) { f.g.rotation.z = (f.i === 0 ? .9 : 0) + (going ? Math.sin(t * 14 + f.i * 2 + f.s) * .4 : 0); });
    }
    pose(1, 0);
    return { group: g, hit: [g], act: function () { dir = -dir; run.go(); return 'rolled'; }, frame: function (t, dt) { pose(run.step(dt), t); } };
  };

  /* ------------------------------------------------------------ dog: the inner eyebrow */
  MAKE.dog = function (K, still) {
    var g = K.group(null, 0, 0, 0), run = runner(2.4, still), up = false, fur = '#e2b07a', dark = '#a8713f', h = K.group(g, 0, 1.25, 0);
    K.ball(.85, fur, { size: [.95, .95, 1], to: h });
    K.ball(.46, '#fff6e6', { at: [.68, -.28, 0], size: [1, .78, 1.05], to: h });
    K.ball(.17, INK, { at: [1.1, -.1, 0], size: [.8, .8, 1.15], line: 0, to: h });
    [-1, 1].forEach(function (s) { K.ball(.34, dark, { at: [-.1, .3, s * .86], size: [.8, 1.55, .38], turn: [s * .3, 0, 0], to: h }); });
    var e = K.group(h), brow = []; K.eyes(e, .74, .16, 0, .33, .13);
    [-1, 1].forEach(function (s) { var b = K.group(h, .76, .44, s * .32); K.pill(.055, .22, dark, { turn: [Math.PI / 2, 0, 0], line: .018, to: b }); brow.push({ g: b, s: s }); });
    K.ball(.8, fur, { at: [-.35, .1, 0], size: [.95, .8, 1.05], to: g }); g.children[0] && (g.children[g.children.length - 1].position.y = .2);
    function pose(p, t) {
      var u = up ? out(span(p, 0, .35)) : 1 - out(span(p, 0, .35));
      brow.forEach(function (b) { b.g.rotation.x = b.s * .55 * u; b.g.position.y = .44 + .1 * u; });
      e.scale.set(1, 1 + .12 * u, 1 + .02 * u); h.rotation.x = .12 * u + (still() ? 0 : Math.sin(t * .8) * .02);
    }
    pose(1, 0);
    return { group: g, hit: [g], act: function () { up = !up; run.go(); return up ? 'up' : 'down'; }, frame: function (t, dt) { pose(run.step(dt), t); }, turn: -1.05 };
  };

  /* ------------------------------------------------------------ rat: squeaks we can't hear */
  MAKE.rat = function (K, still) {
    var g = K.group(), T = K.T, run = runner(2.6, still), fur = '#b9b4c9', pink = '#f5a8bd', b = K.group(g, 0, .62, 0);
    K.ball(.62, fur, { size: [1.25, .92, .92], to: b });
    var h = K.group(b, .82, .16, 0); K.ball(.4, fur, { size: [1.2, .92, .92], to: h }); K.ball(.075, pink, { at: [.49, .0, 0], line: .015, to: h });
    [-1, 1].forEach(function (s) { K.ball(.2, pink, { at: [-.12, .36, s * .26], size: [.35, 1, 1], to: h }); });
    K.eyes(h, .3, .13, 0, .21, .085);
    [[.5, .28], [.5, -.28], [-.45, .3], [-.45, -.3]].forEach(function (q) { K.ball(.12, pink, { at: [q[0], -.5, q[1]], size: [1.4, .7, 1], line: .018, to: b }); });
    var tail = new T.CatmullRomCurve3([[-.7, -.1, 0], [-1.2, -.35, .1], [-1.6, -.2, .35], [-1.95, -.42, .2]].map(function (q) { return new T.Vector3(q[0], q[1], q[2]); }));
    K.mesh(new T.TubeGeometry(tail, 24, .055, 8), pink, { line: .018, to: b });
    var rings = [0, 1, 2].map(function (i) { var r = K.mesh(new T.TorusGeometry(.3, .028, 8, 32, 1.7), '#6c4fd8', { line: 0, flat: 1, to: b }); r.rotation.z = -.55; return { m: r, i: i }; });
    function pose(p, t) {
      var on = p < 1, sh = on && !still() ? Math.sin(t * 38) * .02 : 0;
      b.position.y = .62 + (on && !still() ? Math.abs(Math.sin(p * 18)) * .09 : 0); b.rotation.z = sh; h.rotation.z = on ? .18 : .02;
      rings.forEach(function (r) {
        var q = still() ? .3 + r.i * .3 : (p * 3 + r.i / 3) % 1; r.m.visible = on || (still() && run.done);
        r.m.position.set(1.42 + q * .5, .34 + q * .1, 0); r.m.scale.setScalar(.45 + q * .9);
      });
    }
    pose(1, 0);
    return { group: g, hit: [g], act: function () { run.done = true; run.go(); return 'squeak'; }, frame: function (t, dt) { pose(run.step(dt), t); }, turn: -.45 };
  };

  /* ------------------------------------------------------------ Bea the Beaker, the host */
  function bea(K, still) {
    var T = K.T, g = K.group(), hop = runner(.7, still), P = function (a) { return a.map(function (q) { return new T.Vector2(q[0], q[1]); }); };
    var inn = K.group(g);
    K.mesh(new T.LatheGeometry(P([[0, 0], [.94, 0], [1.06, .1], [1.08, .22], [.94, .58], [.7, 1.04], [0, 1.04]]), 44), '#8fe3cb', { to: inn, line: .035 });
    K.mesh(new T.LatheGeometry(P([[.7, 1.04], [.4, 1.62], [.4, 2.1], [.52, 2.12], [.52, 2.26], [.34, 2.26], [.3, 1.9], [0, 1.9]]), 44), '#effdf9', { to: inn, line: .035 });
    var f = K.group(inn, 0, .55, .9); f.rotation.x = -.32;
    [-1, 1].forEach(function (s) {
      K.ball(.085, INK, { at: [s * .3, .1, .02], line: 0, flat: 1, to: f }); K.ball(.03, '#ffffff', { at: [s * .3 + .03, .14, .1], line: 0, flat: 1, to: f });
      K.ball(.1, '#f29ab8', { at: [s * .48, -.06, -.06], size: [1, .55, .4], line: 0, flat: 1, to: f });
    });
    K.mesh(new T.TorusGeometry(.12, .026, 8, 20, Math.PI), INK, { at: [0, .03, .05], turn: [0, 0, Math.PI], line: 0, flat: 1, to: f });
    var bubs = [0, 1, 2].map(function (i) { return K.ball(.1 + i * .03, '#dff8f0', { line: .02, to: inn }); }), look = 0, want = 0;
    return { group: g, cheer: function (x) { want = x; hop.go(); },
      frame: function (t, dt) {
        var p = hop.step(dt), j = p < 1 ? Math.sin(p * Math.PI) : 0; inn.position.y = j * .35; inn.scale.set(1 - j * .05, 1 + j * .06, 1 - j * .05);
        look += (want - look) * (still() ? 1 : Math.min(1, dt * 5)); g.rotation.y = look;
        bubs.forEach(function (b, i) { var q = still() ? .3 * i + .1 : (t * .22 + i / 3) % 1; b.position.set(Math.sin(t * .9 + i * 2) * .14, 2.05 + q * 1.15, 0); b.scale.setScalar(q > .85 ? Math.max(.01, (1 - q) / .15) : .7 + q * .4); });
      } };
  }

  /* ------------------------------------------------------------ the bench */
  A.bench = function (el, opt) {
    if (!el || !window.ND) return null;
    opt = opt || {};
    var S = {}, B = null, ctx = null, focus = 'bear', AT = { wombat: [-3.55, 0, .1], bear: [0, 0, .75], bee: [3.75, 0, .1] }, waiting = null;
    var cam = { x: 0, z: 13, y: 4.6, wide: true };
    var h = ND.stage(el, { fov: 30, camera: [0, 4.6, 13], look: [0, .9, 0], build: function (c) {
      ctx = c;
      var still = function () { return c.still || ND.calm(); }, K = kit(c), scene = c.scene;
      K.lights(c.small);
      K.box(12, .34, 4.3, .14, '#e6dbff', { at: [0, -.17, 0], to: scene });
      [-5.1, 5.1].forEach(function (x) { K.box(.5, 1, 3.2, .12, '#6c4fd8', { at: [x, -.8, 0], to: scene }); });
      Object.keys(AT).forEach(function (k) {
        var s = S[k] = MAKE[k](K, still); s.group.position.set(AT[k][0], AT[k][1], AT[k][2]); scene.add(s.group);
        s.group.traverse(function (o) { if (o.isMesh) { o.userData.k = k; } }); c.pickables.push(s.group);
      });
      B = bea(K, still); B.group.position.set(1.75, 0, -1.25); B.group.scale.setScalar(.95); scene.add(B.group);
      function aim(snap) {
        var x = cam.wide ? 0 : AT[focus][0], z = cam.wide ? cam.z : 8.8, y = cam.wide ? 4.3 : 3.4, q = snap || still() ? 1 : .09, p = c.camera.position;
        p.x += (x - p.x) * q; p.y += (y - p.y) * q; p.z += (z - p.z) * q; c.camera.lookAt(p.x, cam.wide ? .95 : 1.05, 0);
      }
      if (waiting) { var w = waiting; waiting = null; setTimeout(function () { api.act(w); }, 60); }
      return {
        resize: function (w, hh) { var a = w / hh; cam.wide = a > 1.35; cam.z = Math.max(12.4, 28 / a); aim(true); },
        frame: function (t, dt) { aim(false); for (var k in S) S[k].frame(t, dt); B.frame(t, dt); },
        pick: function (o) { while (o && !(o.userData && o.userData.k)) o = o.parent; if (o) api.act(o.userData.k); }
      };
    } });
    var api = {
      act: function (k) {
        if (!AT[k]) return;
        focus = k;
        var state = S[k] ? S[k].act() : (waiting = k, k === 'bear' ? 'dry' : 'rolled');
        if (B) B.cheer(k === 'wombat' ? -.75 : k === 'bee' ? .7 : -.2);
        if (opt.onAct) opt.onAct(k, state);
        if (h) h.redraw();
      },
      dispose: function () { if (h) h.dispose(); }
    };
    return api;
  };

  /* ------------------------------------------------------------ one specimen on its own */
  A.mini = function (el, kind, opt) {
    if (!el || !window.ND || !MAKE[kind]) return null;
    opt = opt || {};
    var s = null, wide = { wombat: 3.4, bear: 2.9, bee: 3.6, dog: 2.4, rat: 3.1 }[kind];
    var h = ND.stage(el, { fov: 28, camera: [0, 3, 9], look: [0, .9, 0], build: function (c) {
      var still = function () { return c.still || ND.calm(); }, K = kit(c);
      K.lights(true); s = MAKE[kind](K, still); s.group.rotation.y = s.turn || 0; if (kind === 'wombat') s.group.position.x = .5; c.scene.add(s.group); c.pickables.push(s.group);
      return { resize: function (w, hh) { var z = Math.max(6.4, wide * 2.45 / Math.min(1.6, w / hh)); c.camera.position.set(0, 1.1 + z * .2, z); c.camera.lookAt(0, .95, 0); },
        frame: function (t, dt) { s.frame(t, dt); }, pick: function () { api.act(); } };
    } });
    var api = { act: function () { var st = s ? s.act() : ''; if (opt.onAct) opt.onAct(kind, st); if (h) h.redraw(); }, dispose: function () { if (h) h.dispose(); } };
    return api;
  };
})();
