(function () {
  var to = "/work-new/", on = false;
  // 새 Work가 열릴 때만 새 화면으로 보낸다. 꺼져 있으면 기존 Work가 전처럼 열린다.
  function look() {
    fetch(to, {redirect: "manual", cache: "no-store"}).then(
      function (r) { on = r.status === 200; }, function () { on = false; });
  }

  // ---- 메뉴 읽기 ----
  // Work 항목과 나란히 있는 메뉴를 스스로 찾는다. 메인 화면 파일은 고치지 않아도 된다.
  // 이름은 처음 나오는 글자만 쓴다("Knowledge" 옆의 "지식" 같은 작은 설명은 뺀다).
  function name(e) {
    if (e.hasAttribute("data-open-new-work")) return "Work";
    var i, t, n = e.childNodes;
    for (i = 0; i < n.length; i++) if (n[i].nodeType === 3 && (t = n[i].data.trim())) return t;
    var w = document.createTreeWalker(e, 4);
    while (w.nextNode()) if ((t = w.currentNode.data.trim())) return t;
    return "";
  }
  function menus() {
    var work = document.querySelector("[data-open-new-work]"), box = work, all = [], seen, pick;
    if (!work) return [];
    pick = work.tagName + ",a,button";
    for (var up = 0; box && up < 3 && all.length < 2; up++) {
      box = box.parentElement; seen = {}; all = [];
      if (box) Array.prototype.forEach.call(box.children, function (u) {
        var e = u.contains(work) ? work : u.matches(pick) ? u : u.querySelector(pick), t = e ? name(e) : "";
        if (!t || t.length > 20 || seen["$" + t]) return;
        seen["$" + t] = 1; all.push({e: e, unit: u, name: t, work: e === work});
      });
    }
    return all.length > 12 ? [] : all;
  }
  // 기존 환경설정이 숨긴 메뉴인지 본다. 휴대폰에서 메뉴 묶음 전체가 접힌 것은 숨김으로 보지 않는다.
  function gone(m) {
    return [m.unit, m.e].some(function (x) { return x.hidden || getComputedStyle(x).display === "none"; });
  }

  // ---- 메뉴 순서와 표시 (기존 환경설정에 없는 부분) ----
  var first = null, moves = 0;
  function key() {
    var id = window.L1ViewerPrefsIdentity;
    id = typeof id === "string" ? id : id && id.id;
    return "l1workspace:viewer:menu:v1:" + (/^[\w.-]{1,64}$/.test(id || "") ? id : "anonymous");
  }
  function names(x) {
    return Array.isArray(x) ? x.filter(function (t) { return typeof t === "string" && t && t.length <= 20; }).slice(0, 12) : [];
  }
  function load() {
    var x = null;
    try { x = JSON.parse(localStorage.getItem(key())); } catch (e) {}
    return {order: names(x && x.order), hide: names(x && x.hide)};
  }
  function sorted(all, order) {
    var base = first || [];
    function at(m) {
      var i = order.indexOf(m.name), j = base.indexOf(m.name);
      return order.length && i >= 0 ? i : 100 + (j < 0 ? 99 : j);
    }
    return all.slice().sort(function (a, b) { return at(a) - at(b); });
  }
  function apply() {
    var all = menus(), set = load();
    if (all.length < 2) return;
    if (!first) first = all.map(function (m) { return m.name; });
    all.forEach(function (m) {
      var off = !m.work && set.hide.indexOf(m.name) >= 0 && !control(m);
      if (off && !m.unit.hasAttribute("data-l1-menu-off")) { m.unit.setAttribute("data-l1-menu-off", ""); m.unit.style.setProperty("display", "none", "important"); }
      if (!off && m.unit.hasAttribute("data-l1-menu-off")) { m.unit.removeAttribute("data-l1-menu-off"); m.unit.style.removeProperty("display"); }
    });
    // 순서를 정한 적이 없으면 메뉴를 옮기지 않는다. 화면이 계속 되돌리면 그만둔다.
    var want = sorted(all, set.order);
    if ((set.order.length || moves) && moves < 40 && want.some(function (m, i) { return m !== all[i]; })) {
      moves++;
      all.map(function (m) { var c = document.createComment(""); m.unit.parentNode.replaceChild(c, m.unit); return c; })
        .forEach(function (c, i) { c.parentNode.replaceChild(want[i].unit, c); });
    }
  }
  // 새 Work가 같은 메뉴를 그리도록 지금 보이는 이름과 순서를 남긴다. 업무 내용은 넣지 않는다.
  function share() {
    var all = menus(), show = all.filter(function (m) { return m.work || !gone(m); }).map(function (m) { return m.name; }),
      theme = document.documentElement.getAttribute("data-l1pref-theme"), text;
    text = JSON.stringify({home: location.pathname, items: all.length > 1 ? show : [], theme: theme || "", prefs: !!gear()});
    try { if (localStorage.getItem("l1-menu") !== text) localStorage.setItem("l1-menu", text); } catch (e) {}
  }
  function sync() { apply(); share(); }

  // ---- 환경설정 창에 덧붙이는 칸 ----
  function gear() {
    return document.getElementById("l1pref-open") || Array.prototype.filter.call(document.querySelectorAll("button,a"), function (b) {
      return !b.closest("#l1pref-dialog") && /^(Viewer )?환경설정$/.test(name(b));
    })[0] || null;
  }
  // 기존 환경설정이 이미 표시 여부를 다루는 메뉴면 그 칸을 그대로 쓴다.
  function control(m) {
    var dialog = document.getElementById("l1pref-dialog"), id = m.e.getAttribute("data-view") || m.e.id.replace(/-open$/, "");
    return !!dialog && Array.prototype.some.call(dialog.querySelectorAll("input[type=checkbox]"), function (c) {
      if (c.closest("[data-l1-menu-set]")) return false;
      var g = c.getAttribute("data-group"), l = c.closest("label");
      if (g && g !== "nav") return false;
      return (g && id && c.getAttribute("data-key") === id) || (!!l && l.textContent.trim() === m.name);
    });
  }
  var draft = null, box = null, note = null;
  function make(tag, text, cls) {
    var n = document.createElement(tag);
    if (text) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }
  function paint(focus) {
    if (!box) return;
    while (box.children.length > 1) box.removeChild(box.lastChild);
    var all = sorted(menus(), draft.order);
    all.forEach(function (m, i) {
      var row = make("div"), left = make("label", "", "l1pref-check"), own = !m.work && !control(m), c;
      row.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:8px";
      if (own) {
        c = make("input"); c.type = "checkbox"; c.checked = draft.hide.indexOf(m.name) < 0;
        c.addEventListener("change", function () {
          draft.hide = draft.hide.filter(function (t) { return t !== m.name; });
          if (!c.checked) draft.hide.push(m.name);
          note.textContent = "저장을 누르면 메뉴에 반영돼요.";
        });
        left.appendChild(c);
      }
      left.appendChild(make("span", m.name + (!own && !m.work && gone(m) ? " (숨김)" : ""))); row.appendChild(left);
      var keys = make("span"); keys.style.cssText = "display:flex;gap:6px";
      [["↑", "위로", -1], ["↓", "아래로", 1]].forEach(function (k) {
        var b = make("button", k[0], "l1pref-secondary");
        b.type = "button"; b.setAttribute("aria-label", m.name + " " + k[1]); b.disabled = !all[i + k[2]];
        b.style.cssText = "min-width:40px;min-height:36px;border-radius:8px;font:inherit";
        b.addEventListener("click", function () {
          var o = all.map(function (x) { return x.name; });
          o.splice(i + k[2], 0, o.splice(i, 1)[0]); draft.order = o;
          note.textContent = "저장을 누르면 메뉴에 반영돼요."; paint(m.name + " " + k[1]);
        });
        keys.appendChild(b);
      });
      row.appendChild(keys); box.appendChild(row);
    });
    note = make("p", "이 순서와 표시가 새 Work 화면의 메뉴에도 그대로 나와요.", "l1pref-status"); note.setAttribute("role", "status"); box.appendChild(note);
    if (focus) {
      note.textContent = "저장을 누르면 메뉴에 반영돼요.";
      var hit = Array.prototype.filter.call(box.querySelectorAll("button"), function (b) { return b.getAttribute("aria-label") === focus; })[0];
      if (hit && hit.disabled) hit = hit.previousSibling || hit.nextSibling;
      if (hit) hit.focus();
    }
  }
  function extend() {
    var dialog = document.getElementById("l1pref-dialog"), body = dialog && dialog.querySelector(".l1pref-body"),
      save = dialog && dialog.querySelector(".l1pref-primary");
    if (!body || !save || menus().length < 2 || (box && box.isConnected)) return;
    box = make("fieldset", "", "l1pref-group"); box.setAttribute("data-l1-menu-set", "");
    box.style.gridTemplateColumns = "1fr";
    box.appendChild(make("legend", "메뉴 순서와 표시"));
    draft = load(); paint();
    body.insertBefore(box, body.children[1] || null);
    dialog.addEventListener("click", function (ev) {
      var b = ev.target.closest && ev.target.closest("button");
      if (!b || box.contains(b)) return;
      if (b === save) {
        try {
          if (draft.order.length || draft.hide.length) localStorage.setItem(key(), JSON.stringify(draft));
          else localStorage.removeItem(key());
        } catch (e) {}
      } else if (/초기화/.test(b.textContent)) { draft = {order: [], hide: []}; paint(); note.textContent = "처음 순서로 돌려요. 저장을 누르면 반영돼요."; }
    }, true);
    var was = dialog.hidden;
    new MutationObserver(function () {
      if (dialog.hidden === was) return;
      was = dialog.hidden;
      if (!was) { draft = load(); paint(); return; }
      sync(); leave();
    }).observe(dialog, {attributes: true, attributeFilter: ["hidden"]});
  }

  // ---- 새 Work에서 돌아왔을 때 ----
  var back = "";
  // 뒤로 가면 보던 업무와 위치가 그대로 남는다. 뒤로 가지지 않으면 새 Work 주소로 간다.
  function leave() {
    if (!back) return;
    var b = back; back = "";
    window.setTimeout(function () { if (document.visibilityState === "visible") location.replace(b); }, 600);
    history.back();
  }
  function take(k) {
    var v = null;
    try { v = sessionStorage.getItem(k); sessionStorage.removeItem(k); } catch (e) {}
    return v;
  }
  // 새 Work에서 Today나 Knowledge를 누르고 돌아왔으면 그 메뉴를 대신 눌러 준다.
  // 메뉴 설정을 누르고 왔으면 환경설정을 열고, 닫으면 보던 업무로 돌아간다.
  function resume() {
    var want = take("l1-open"), from = take("l1-back") || "";
    if (!want) return;
    var left = 20;
    (function press() {
      var hit = want === "*prefs" ? gear() : (menus().filter(function (m) { return m.name === want; })[0] || {}).e;
      if (hit) {
        hit.click();
        if (want === "*prefs") window.setTimeout(function () {
          var d = document.getElementById("l1pref-dialog");
          extend();
          if (d && !d.hidden && box && from.indexOf(to) === 0) back = from;
        }, 0);
        return;
      }
      if (left--) window.setTimeout(press, 100);
    })();
  }

  var wait = 0;
  function soon() { if (!wait) wait = window.setTimeout(function () { wait = 0; extend(); sync(); }, 120); }
  function start() {
    extend(); sync(); resume();
    var all = menus();
    if (all.length > 1) new MutationObserver(soon).observe(all[0].unit.parentNode,
      {childList: true, subtree: true, attributes: true, attributeFilter: ["class", "hidden", "style"]});
    new MutationObserver(soon).observe(document.documentElement, {attributes: true, attributeFilter: ["data-l1pref-theme"]});
  }
  look();
  window.addEventListener("focus", look);
  window.setInterval(look, 60000);
  window.addEventListener("storage", function (e) { if (!e.key || e.key.indexOf("l1workspace:viewer:") === 0) soon(); });
  window.addEventListener("l1viewer:profile-changed", soon);
  window.addEventListener("pageshow", function (e) { if (e.persisted) { look(); soon(); resume(); } });
  if (document.readyState === "complete") start(); else window.addEventListener("load", start);
  window.addEventListener("click", function (ev) {
    window.setTimeout(extend, 0);
    var hit = ev.target.closest && ev.target.closest("[data-open-new-work]");
    if (!hit || !on) return;
    ev.preventDefault();
    ev.stopImmediatePropagation();
    share();
    if (ev.ctrlKey || ev.metaKey || ev.shiftKey) { window.open(to, "_blank", "noopener"); return; }
    location.assign(to);
  }, true);
})();
